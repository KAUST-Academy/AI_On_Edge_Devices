#!/usr/bin/env python3
"""Module SY-15 lab: profile the Day 11 reader with four tools.

Runs on: the Raspberry Pi 5 (or the laptop).
Needs:   the Day 8 environment (ultralytics, opencv-python, numpy), psutil,
         and line_profiler (pip install line_profiler). The Day 11 folder
         with stream_detect.py and the Day 8 folder with pi/detector.py.

The script imports stream_detect.py of Day 11 and runs its function main()
under one tool. It does not change the file of Day 11. Give the arguments of
stream_detect.py after the name of the tool:

    python profile_reader.py time      clip.mp4 --in-order --model M --imgsz 320
    python profile_reader.py functions clip.mp4 --in-order --model M --imgsz 320
    python profile_reader.py lines     clip.mp4 --in-order --model M --imgsz 320
    python profile_reader.py threads   rtsp://localhost:8554/cam --model M --seconds 30

time       Part A. A timer with time.perf_counter_ns() around the step
           "detect" of each frame. Prints the median, the 95th percentile,
           the slowest frame, and the time outside the three timed steps
           of the model. Task A1 is in this mode.
functions  Part B. cProfile: the time of each function. Saves the profile
           in reader.prof and prints the functions with the most time.
lines      Part C. line_profiler: the time of each line of three functions:
           the step "detect", the method take() of the reader, and main().
threads    Part D. psutil: the CPU percent and the memory of the process
           each second, and the CPU percent of each thread at the end.
           Task D1 is in this mode.

Each mode also accepts --day11 DIR (the folder with stream_detect.py,
default ../../day11) and --check (test the tasks and stop).
"""
import argparse
import cProfile
import os
import pstats
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
# The module folder modules/SY-15/. The complete script is in solutions/.
LAB = os.path.dirname(HERE) if os.path.basename(HERE) == "solutions" else HERE
DEFAULT_DAY11 = os.path.join(LAB, "..", "..", "day11")
MODES = ("time", "functions", "lines", "threads")


# ------------------------------------------------------------- Task A1
def timed(function, times_ms):
    """Return a new function that calls function and measures each call.

    The new function takes the same arguments and returns the same value as
    function. Before the call it reads time.perf_counter_ns(), after the call
    it reads the clock again, and it appends the difference in milliseconds
    to the list times_ms.
    """
    def wrapper(*args, **kwargs):
        # TODO (student), Task A1: read time.perf_counter_ns() before and
        # after the call, and append the difference in ms (divide the
        # nanoseconds by 1e6) to times_ms. Return the result of the call.
        return function(*args, **kwargs)
    return wrapper


def check_task_a1():
    times = []
    slow = timed(lambda x: (time.sleep(0.02), x * 2)[1], times)
    values = [slow(3), slow(4)]
    return (values == [6, 8] and len(times) == 2
            and all(19.0 <= value <= 60.0 for value in times))


# ------------------------------------------------------------- Task D1
def thread_percent(before, after, seconds):
    """Return {thread id: CPU percent} from two readings of the threads.

    before and after are dicts {thread id: (user seconds, system seconds)},
    read at the start and at the end of a window of seconds. The CPU percent
    of a thread is 100 x (CPU time in the window) / seconds. A thread that
    is only in after started in the window: its CPU time starts at 0. A
    thread that is only in before ended in the window: leave it out.
    """
    # TODO (student), Task D1: make a dict. For each thread id of after,
    # take the CPU time (user + system) of after minus the CPU time of
    # before (0 if the thread is not in before), and convert it to a percent
    # of seconds. Return the dict.
    return None


def check_task_d1():
    before = {1: (2.0, 0.5), 2: (10.0, 0.0), 3: (1.0, 1.0)}
    after = {1: (2.5, 0.5), 2: (11.8, 0.2), 4: (0.3, 0.0)}
    result = thread_percent(before, after, 2.0)
    if result is None or sorted(result) != [1, 2, 4]:
        return False
    expected = {1: 25.0, 2: 100.0, 4: 15.0}
    return all(abs(result[tid] - value) < 1e-6 for tid, value in expected.items())


# ------------------------------------------------------------- helpers
def percentile(values, percent):
    """The percentile of a list with the nearest-rank rule (Day 9)."""
    ordered = sorted(values)
    rank = max(1, -(-len(ordered) * percent // 100))
    return ordered[int(rank) - 1]


def import_reader(day11):
    """Import stream_detect.py of the folder day11. Return the module."""
    path = os.path.abspath(day11)
    if not os.path.isfile(os.path.join(path, "stream_detect.py")):
        sys.exit("ERROR: no file stream_detect.py in %s. Give the folder with --day11."
                 % path)
    sys.path.insert(0, path)
    import stream_detect
    return stream_detect


def run_main(reader, arguments):
    """Run main() of stream_detect.py with the given arguments."""
    sys.argv = ["stream_detect.py"] + arguments
    status = reader.main()
    if status:
        sys.exit("ERROR: stream_detect.py stopped with status %s. If Task C1 of "
                 "Day 11 is not complete, add --day11 ../../day11/solutions." % status)


def wrap_detector(reader, change):
    """Let change(run) replace the function "detect" of stream_detect.py."""
    original = reader.load_detector

    def load(args):
        run, imgsz = original(args)
        return change(run), imgsz
    reader.load_detector = load


def need_model(arguments):
    if "--model" not in arguments:
        sys.exit("ERROR: give a model with --model. The tools profile the step detect.")


def thread_names():
    """Return {thread id: name}: the names of Python threads, else the name of Linux."""
    names = {}
    for thread in threading.enumerate():
        if thread.native_id is not None:
            names[thread.native_id] = thread.name
    task = "/proc/self/task"
    if os.path.isdir(task):
        for tid in os.listdir(task):
            try:
                with open(os.path.join(task, tid, "comm")) as handle:
                    names.setdefault(int(tid), handle.read().strip())
            except OSError:
                pass
    return names


# ------------------------------------------------------------- the modes
def mode_time(reader, arguments, options):
    """Part A: a timer around the step detect of each frame."""
    need_model(arguments)
    step_ms, model_ms = [], []

    def change(run):
        def run_and_keep(frame):
            output, ms, count = run(frame)
            model_ms.append(ms)
            return output, ms, count
        return timed(run_and_keep, step_ms)

    wrap_detector(reader, change)
    run_main(reader, arguments)
    if not step_ms:
        sys.exit("ERROR: no frame reached the detector.")
    # The three warm-up runs of stream_detect.py are not in the lists: the
    # timer starts after load_detector().
    outside = [step - model for step, model in zip(step_ms, model_ms)]
    slowest = max(range(len(step_ms)), key=step_ms.__getitem__)
    print()
    print("Step detect, timed with perf_counter_ns, %d frames:" % len(step_ms))
    print("  median %.1f ms   p95 %.1f ms   max %.1f ms (frame %d)"
          % (percentile(step_ms, 50), percentile(step_ms, 95), step_ms[slowest],
             slowest + 1))
    print("  model time of the package (three steps): median %.1f ms"
          % percentile(model_ms, 50))
    print("  outside the three steps: median %.1f ms (%.0f percent of the step)"
          % (percentile(outside, 50),
             100.0 * percentile(outside, 50) / percentile(step_ms, 50)))
    print("  first 5 frames: " + " ".join("%.1f" % value for value in step_ms[:5]))
    with open(options.out_times, "w") as handle:
        handle.write("frame,step_ms,model_ms\n")
        for number, (step, model) in enumerate(zip(step_ms, model_ms), 1):
            handle.write("%d,%.3f,%.3f\n" % (number, step, model))
    print("The time of each frame is in %s." % options.out_times)


def mode_functions(reader, arguments, options):
    """Part B: cProfile on main(). Only the main thread is profiled."""
    profiler = cProfile.Profile()
    start = time.perf_counter()
    profiler.runcall(run_main, reader, arguments)
    wall = time.perf_counter() - start
    profiler.dump_stats(options.out_prof)
    stats = pstats.Stats(options.out_prof)
    stats.strip_dirs()
    print()
    print("cProfile: %.1f s of wall time. The profile is in %s." % (wall, options.out_prof))
    print("\n=== The functions with the most own time (tottime) ===")
    stats.sort_stats("tottime").print_stats(options.top)
    print("=== The functions with the most time with their calls (cumtime) ===")
    stats.sort_stats("cumulative").print_stats(options.top)


def mode_lines(reader, arguments, options):
    """Part C: line_profiler on three functions."""
    need_model(arguments)
    try:
        from line_profiler import LineProfiler
    except ImportError:
        sys.exit("ERROR: the package line_profiler is not installed. "
                 "Run: pip install line_profiler")
    profiler = LineProfiler()

    def change(run):
        # run is made inside load_detector(). Add it to the profiler now.
        return profiler(run)

    wrap_detector(reader, change)
    profiler.add_function(reader.InOrderReader.take)
    profiler.add_function(reader.NewestFrameReader.take)
    main = reader.main
    reader.main = profiler(main)
    run_main(reader, arguments)
    reader.main = main
    with open(options.out_lines, "w") as handle:
        profiler.print_stats(stream=handle, output_unit=1e-3, stripzeros=True)
    profiler.print_stats(output_unit=1e-3, stripzeros=True)
    print("The profile is also in %s." % options.out_lines)


def mode_threads(reader, arguments, options):
    """Part D: psutil reads the process each second, in a second thread."""
    try:
        import psutil
    except ImportError:
        sys.exit("ERROR: the package psutil is not installed. Run: pip install psutil")
    process = psutil.Process()
    stop = threading.Event()
    rows, seen, names = [], {}, {}
    state = {"start": None, "first": None}
    begin = time.monotonic()

    def read_threads():
        return {thread.id: (thread.user_time, thread.system_time)
                for thread in process.threads()}

    # The window of the threads starts when the stream opens, after the
    # import and the load of the model.
    open_capture = reader.open_capture

    def open_and_mark(url, threads):
        capture = open_capture(url, threads)
        state["first"] = read_threads()
        state["start"] = time.monotonic()
        return capture
    reader.open_capture = open_and_mark

    def sample():
        process.cpu_percent(None)            # the first reading starts the window
        while not stop.wait(options.interval):
            memory = process.memory_info()
            rows.append((time.monotonic() - begin, process.cpu_percent(None),
                         memory.rss / 1048576.0, process.num_threads(),
                         state["start"] is not None))
            # A thread can end before the last reading: keep its last values.
            seen.update(read_threads())
            names.update(thread_names())

    watcher = threading.Thread(target=sample, name="psutil-watcher", daemon=True)
    watcher.start()
    try:
        run_main(reader, arguments)
    finally:
        stop.set()
        watcher.join(timeout=2)
        seen.update(read_threads())
        names.update(thread_names())
        end = time.monotonic()

    print()
    print("psutil, one row each %.1f s (* = the stream is open):" % options.interval)
    print("  time_s  cpu_pct  rss_mb  threads")
    for row in rows:
        print("  %6.1f  %7.1f  %6.1f  %7d %s" % (row[:4] + ("*" if row[4] else "",)))
    busy = [row[1] for row in rows if row[4]][1:]
    if busy:
        mean = sum(busy) / len(busy)
        print("Mean CPU percent with the stream open: %.0f (%.1f busy cores). "
              "Peak RSS: %.1f MB." % (mean, mean / 100.0, max(row[2] for row in rows)))
    if state["start"] is None:
        return
    seconds = end - state["start"]
    percent = thread_percent(state["first"], seen, seconds)
    if percent is None:
        print("Task D1: not complete (no CPU percent of each thread)")
        return
    print("\nCPU percent of each thread with the stream open, %.1f s "
          "(threads above 1 percent):" % seconds)
    print("  thread_id  cpu_pct  name")
    for tid, value in sorted(percent.items(), key=lambda item: -item[1]):
        if value >= 1.0:
            print("  %9d  %7.1f  %s" % (tid, value, names.get(tid, "?")))
    print("Sum of the threads: %.0f percent. Threads seen in the window: %d, "
          "alive at the end: %d." % (sum(percent.values()), len(seen),
                                     process.num_threads()))


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0], allow_abbrev=False,
        epilog="All other arguments go to stream_detect.py.")
    parser.add_argument("mode", nargs="?", choices=MODES, help="the tool")
    parser.add_argument("--day11", default=DEFAULT_DAY11,
                        help="the folder with stream_detect.py (default ../../day11)")
    parser.add_argument("--check", action="store_true", help="test the tasks and stop")
    parser.add_argument("--top", type=int, default=12,
                        help="functions in each cProfile table (default 12)")
    parser.add_argument("--interval", type=float, default=1.0,
                        help="seconds between two psutil readings (default 1)")
    parser.add_argument("--out-times", default="frame_times.csv")
    parser.add_argument("--out-prof", default="reader.prof")
    parser.add_argument("--out-lines", default="reader_lines.txt")
    options, arguments = parser.parse_known_args()

    a1, d1 = check_task_a1(), check_task_d1()
    print("Task A1: %s" % ("complete" if a1 else "not complete"))
    print("Task D1: %s" % ("complete" if d1 else "not complete"))
    if options.check:
        return 0
    if options.mode is None:
        parser.error("give a mode: " + ", ".join(MODES))
    if options.mode == "time" and not a1:
        sys.exit("Complete Task A1 first.")
    reader = import_reader(options.day11)
    {"time": mode_time, "functions": mode_functions, "lines": mode_lines,
     "threads": mode_threads}[options.mode](reader, arguments, options)
    return 0


if __name__ == "__main__":
    sys.exit(main())
