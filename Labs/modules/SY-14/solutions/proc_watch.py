#!/usr/bin/env python3
"""Module SY-14 lab, Part C: read the counters of the kernel without a tool.

Runs on: the Raspberry Pi 5, or any Linux computer. It needs Python 3.8 or
         later and no package.
Use:     python3 proc_watch.py PID
         python3 proc_watch.py PID --interval 1 --count 20 --csv watch.csv
         python3 proc_watch.py --check
Output:  one line for each interval: the CPU percent of the process, its
         memory, its threads, the split of the CPU time of the whole system,
         the load average, the available memory, the temperature, and the
         clock of core 0.

The script reads the same files as top, htop, free, and vmstat: /proc/PID/stat,
/proc/PID/status, /proc/stat, /proc/loadavg, /proc/meminfo, and two files of
/sys. A counter of the kernel only grows. The script reads each counter two
times and divides the difference by the time between the two readings.
"""
import argparse
import csv
import os
import sys
import time

# The kernel counts the CPU time in ticks. Most Linux systems have 100 ticks
# in one second. "getconf CLK_TCK" prints the value.
TICKS_PER_SECOND = os.sysconf("SC_CLK_TCK")

# The columns of the line "cpu" of /proc/stat, in this order (man 5 proc).
CPU_FIELDS = ["user", "nice", "system", "idle", "iowait", "irq", "softirq", "steal"]


def cpu_percent(ticks_before, ticks_after, seconds, ticks_per_second=TICKS_PER_SECOND):
    """Return the CPU percent of one process in the interval, as a float.

    ticks_before, ticks_after: the CPU time of the process (user time plus
    system time) in ticks, at the start and at the end of the interval.
    seconds: the wall-clock time of the interval.

    100 percent is one core that is busy for the full interval. A process
    with 4 busy threads on 4 cores gives 400 percent, as in top.
    """
    cpu_seconds = (ticks_after - ticks_before) / float(ticks_per_second)
    return 100.0 * cpu_seconds / seconds


def cpu_split(before, after):
    """Return the share of each CPU state of the whole system, in percent.

    before, after: two dictionaries with the keys of CPU_FIELDS and the
    counters of the line "cpu" of /proc/stat, in ticks.
    Return a dictionary with the keys "us", "sy", "id", and "wa", as in the
    last columns of vmstat:
      us = (user + nice) of the interval, in percent of all ticks
      sy = (system + irq + softirq) of the interval, in percent of all ticks
      id = idle of the interval, in percent of all ticks
      wa = iowait of the interval, in percent of all ticks
    All ticks: the sum of the differences of the eight fields.
    """
    delta = {name: after[name] - before[name] for name in CPU_FIELDS}
    total = float(sum(delta.values())) or 1.0
    return {
        "us": 100.0 * (delta["user"] + delta["nice"]) / total,
        "sy": 100.0 * (delta["system"] + delta["irq"] + delta["softirq"]) / total,
        "id": 100.0 * delta["idle"] / total,
        "wa": 100.0 * delta["iowait"] / total,
    }


def check_task_c1():
    """Test cpu_percent: 350 ticks in 1 s at 100 ticks/s is 350 percent."""
    value = cpu_percent(1000, 1350, 1.0, 100)
    if not isinstance(value, float):
        return False
    return abs(value - 350.0) < 1e-9 and abs(cpu_percent(0, 50, 2.0, 100) - 25.0) < 1e-9


def check_task_c2():
    """Test cpu_split with an interval of 400 ticks on 4 cores."""
    before = dict.fromkeys(CPU_FIELDS, 0)
    after = {"user": 200, "nice": 20, "system": 30, "idle": 100, "iowait": 40,
             "irq": 4, "softirq": 6, "steal": 0}
    value = cpu_split(before, after)
    if not isinstance(value, dict):
        return False
    expected = {"us": 55.0, "sy": 10.0, "id": 25.0, "wa": 10.0}
    try:
        return all(abs(value[key] - expected[key]) < 1e-9 for key in expected)
    except (KeyError, TypeError):
        return False


def read_text(path):
    with open(path, encoding="ascii", errors="replace") as handle:
        return handle.read()


def process_ticks(pid):
    """Return the user time plus the system time of a process, in ticks.

    The second field of /proc/PID/stat is the name of the program in
    brackets, and the name can have spaces. Split the line after the last
    ")". utime and stime are then the 12th and the 13th value.
    """
    text = read_text("/proc/%d/stat" % pid)
    values = text[text.rindex(")") + 2:].split()
    return int(values[11]) + int(values[12])


def process_status(pid):
    """Return the resident memory, its peak (both in MB), and the threads."""
    fields = {}
    for line in read_text("/proc/%d/status" % pid).splitlines():
        name, _, value = line.partition(":")
        fields[name] = value.split()
    rss_mb = int(fields["VmRSS"][0]) / 1024.0 if "VmRSS" in fields else 0.0
    hwm_mb = int(fields["VmHWM"][0]) / 1024.0 if "VmHWM" in fields else 0.0
    return rss_mb, hwm_mb, int(fields["Threads"][0])


def system_ticks():
    """Return the counters of the line "cpu" of /proc/stat as a dictionary."""
    line = read_text("/proc/stat").splitlines()[0]
    values = [int(v) for v in line.split()[1:len(CPU_FIELDS) + 1]]
    return dict(zip(CPU_FIELDS, values))


def load_1min():
    return float(read_text("/proc/loadavg").split()[0])


def available_mb():
    for line in read_text("/proc/meminfo").splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 1024.0
    return None


def temperature_c():
    try:
        return int(read_text("/sys/class/thermal/thermal_zone0/temp")) / 1000.0
    except (OSError, ValueError):
        return None


def clock_mhz():
    try:
        return int(read_text("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq")) / 1000.0
    except (OSError, ValueError):
        return None


def show(value, pattern):
    return "-" if value is None else pattern % value


def main():
    parser = argparse.ArgumentParser(description="Read the CPU and memory counters of a process.")
    parser.add_argument("pid", type=int, nargs="?", help="the process ID (see pgrep)")
    parser.add_argument("--interval", type=float, default=1.0, help="seconds between lines (default 1)")
    parser.add_argument("--count", type=int, default=20, help="number of lines (default 20)")
    parser.add_argument("--csv", default=None, help="also write the lines into this CSV file")
    parser.add_argument("--check", action="store_true", help="check tasks C1 and C2, then stop")
    args = parser.parse_args()

    ready = True
    for name, check in (("C1", check_task_c1), ("C2", check_task_c2)):
        if check():
            print("Task %s: complete" % name)
        else:
            print("Task %s: not complete" % name)
            ready = False
    if args.check:
        return
    if not ready:
        print("Complete the tasks in proc_watch.py, then run the script again.")
        return
    if args.pid is None:
        parser.error("give the process ID, for example: python3 proc_watch.py $(pgrep -f bench_detect)")
    if not os.path.exists("/proc/%d" % args.pid):
        sys.exit("No process with the ID %d." % args.pid)

    print("Process %d. One line every %.1f s. %d ticks in one second."
          % (args.pid, args.interval, TICKS_PER_SECOND))
    header = ("time_s", "cpu_pct", "rss_mb", "hwm_mb", "threads", "us", "sy", "id", "wa",
              "load1", "avail_mb", "temp_c", "clock_mhz")
    print("%6s %7s %7s %7s %7s | %5s %5s %5s %5s | %5s %8s %6s %6s" % header)
    rows = []
    start = time.monotonic()
    ticks = process_ticks(args.pid)
    system = system_ticks()
    moment = time.monotonic()
    try:
        for _ in range(args.count):
            time.sleep(args.interval)
            try:
                new_ticks = process_ticks(args.pid)
                rss_mb, hwm_mb, threads = process_status(args.pid)
            except (OSError, ValueError):
                print("The process %d has stopped." % args.pid)
                break
            new_system = system_ticks()
            now = time.monotonic()
            percent = cpu_percent(ticks, new_ticks, now - moment)
            split = cpu_split(system, new_system)
            row = (now - start, percent, rss_mb, hwm_mb, threads, split["us"], split["sy"],
                   split["id"], split["wa"], load_1min(), available_mb(), temperature_c(),
                   clock_mhz())
            rows.append(row)
            print("%6.1f %7.1f %7.1f %7.1f %7d | %5.1f %5.1f %5.1f %5.1f | %5.2f %8s %6s %6s"
                  % (row[:10] + (show(row[10], "%.0f"), show(row[11], "%.1f"),
                                 show(row[12], "%.0f"))), flush=True)
            ticks, system, moment = new_ticks, new_system, now
    except KeyboardInterrupt:
        pass
    if args.csv and rows:
        with open(args.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)
        print("Saved: %s (%d lines)" % (args.csv, len(rows)))
    if rows:
        mean = sum(r[1] for r in rows) / len(rows)
        print("Mean CPU percent of the process: %.1f, that is %.2f busy cores." % (mean, mean / 100.0))


if __name__ == "__main__":
    main()
