# SY-15 lab: profiling a Python inference application

**Goal.** You profile the stream reader of the Day 11 lab with the Day 8
detector on the Raspberry Pi 5. Four tools give four views: a timer with
`time.perf_counter_ns()` for each frame, `cProfile` for each function,
`line_profiler` for each line, and `psutil` for the process and its
threads. You find the slowest frame and the place that costs the most time
in each frame.

**Deliverable.** The file `report.md` with the tables of Parts A to D, the
answers of the questions, and the Decision Log.

**Time.** 30 minutes of work.

| Part | Content | Time |
|---|---|---|
| A | A fixed clip, and a timer around the detect step: Task A1 | 8 min |
| B | `cProfile`: the time of each function | 8 min |
| C | `line_profiler`: the time of each line | 6 min |
| D | `psutil`: the process and each thread on the live stream: Task D1 | 8 min |

## Hardware

| Item | Number for each group | Note |
|---|---|---|
| Raspberry Pi 5 (8 GB) with the active cooler and the camera | 1 | With the microSD card of the course, the folder `~/edgeai/day08/` of Day 8, and MediaMTX in `~/mediamtx/` (Day 11) |
| Power supply for the Raspberry Pi 5 | 1 | 27 W, USB-C |
| Laptop | 1 | In the same network as the Raspberry Pi |

## Software

| Tool | Version | Note |
|---|---|---|
| Raspberry Pi OS (64-bit) with the environment `~/yolo` | the card of the course | `ultralytics`, `opencv-python`, `numpy`, and `psutil` are in `~/yolo` (`Labs/hardware/HW-04/`). |
| `line_profiler` | 5.1.0 | Install it in `~/yolo`: `pip install line_profiler` |
| MediaMTX with `mediamtx_cam.yml` | v1.21.1 | The RTSP server of the Day 11 lab (`Labs/hardware/HW-06/`) |
| `ffmpeg` | the version of the card | Records the clip of Part A |
| SSH client on the laptop | no version | Two terminals: one for MediaMTX, one for the tools |

`NN` is the number of your group.

## Files

| File | Content |
|---|---|
| `report.md` | The report to hand in. Fill it during the lab. |
| `profile_reader.py` | The four tools. **Tasks A1 and D1** are in this file. |
| `solutions/profile_reader.py` | The script with both tasks complete |
| `solutions/report_example.md` | An example report with the form of each answer |

`profile_reader.py` imports `day11/stream_detect.py`, the reader of the
Day 11 lab, and runs its function `main()` under one tool. It does not
change the file of Day 11. Give the arguments of the reader after the name
of the tool.
The script looks for the Day 11 folder at `../../day11`. If Task C1 of
Day 11 is not complete, add `--day11 ../../day11/solutions` to each
command.

The script writes `frame_times.csv` (Part A), `reader.prof` (Part B), and
`reader_lines.txt` (Part C) in the current folder. The reader adds
one row to `results.csv` for each run.

## Steps

Write each result in `report.md` when you get it.

### Before the lab

On the laptop, in the folder `Labs/`:

```bash
scp -r day11 edge@pi-NN.local:~/edgeai/
ssh edge@pi-NN.local mkdir -p edgeai/modules
scp -r modules/SY-15 edge@pi-NN.local:~/edgeai/modules/
ssh edge@pi-NN.local          # terminal 1
ssh edge@pi-NN.local          # terminal 2, in a second window
```

In terminal 2:

```bash
source ~/yolo/bin/activate
pip install line_profiler
cd ~/edgeai/modules/SY-15
M=../../day08/models/cupbottle_320_ncnn_model
```

### Part A: a fixed clip and a timer (8 min)

1. **Record the clip (3 min).** Start MediaMTX in terminal 1:

   ```bash
   cd ~/mediamtx && ./mediamtx mediamtx_cam.yml
   ```

   Wait for `stream is available and online`. Point the camera at the
   objects of your Day 8 model. In terminal 2, record 10 seconds:

   ```bash
   ffmpeg -rtsp_transport tcp -i rtsp://localhost:8554/cam -t 10 -c copy clip.mp4
   ```

   Then stop MediaMTX in terminal 1 with `Ctrl+C`. MediaMTX encodes the
   camera in software and uses CPU time. The clip is the fixed input of
   Parts A to C: each run reads the same frames.

2. **Task A1 (2 min).** Open `profile_reader.py`. Complete the function
   `timed`: the wrapper reads `time.perf_counter_ns()` before and after the
   call, and appends the difference in milliseconds to the list. Check:

   ```bash
   python profile_reader.py --check
   ```

   The script prints `Task A1: complete`.

3. **Time each frame (3 min).**

   ```bash
   python profile_reader.py time clip.mp4 --in-order --model $M --seconds 0
   ```

   `--in-order` reads each frame of the clip once, in the main thread.
   `--seconds 0` stops at the end of the clip. The reader warms up the model
   with 3 runs before the timer starts. At the end the script prints:

   ```
   Step detect, timed with perf_counter_ns, ... frames:
     median ... ms   p95 ... ms   max ... ms (frame ...)
     model time of the package (three steps): median ... ms
     outside the three steps: median ... ms (... percent of the step)
     first 5 frames: ...
   ```

   Fill the table of Part A. Write also the processed frame rate of the
   `RESULT` line. Answer questions 1 and 2.

### Part B: the time of each function (8 min)

1. **Profile (4 min).**

   ```bash
   python profile_reader.py functions clip.mp4 --in-order --model $M --seconds 0
   ```

   The script prints two tables: the functions sorted by their own time
   (`tottime`) and sorted by their total time (`cumtime`).

2. **Read the tables (4 min).** Fill the table of Part B: the five functions
   with the largest `tottime`, with `ncalls`, `tottime`, and the time of one
   call in ms. Mark each row as a cost of the start (imports, model load) or
   a cost of each frame. In the `cumtime` table, find `run` and the method
   `read` of `cv2.VideoCapture`, and give the time of one frame for each.

   To look again at the profile, use the browser of `pstats`:

   ```bash
   python -m pstats reader.prof
   reader.prof% sort cumulative
   reader.prof% stats 20
   reader.prof% callees run
   reader.prof% quit
   ```

   Compare the processed frame rate of the `RESULT` line with the value of
   Part A. Answer question 3.

### Part C: the time of each line (6 min)

1. **Profile (3 min).**

   ```bash
   python profile_reader.py lines clip.mp4 --in-order --model $M --seconds 0
   less reader_lines.txt
   ```

   The script profiles three functions: `run` (the detect step of the
   reader), `take` of the two reader classes, and `main`. The output of
   `main` is long. In `less`, type `/Function: run` to find the step.

2. **Read the lines (3 min).** Fill the table of Part C: the `% Time` of the
   model line and of the drawing line in `run`, and the `% Time` of `take`,
   of `detect`, and of `load_detector` in `main`. Answer question 4.

### Part D: the process and its threads (8 min)

1. **Task D1 (3 min).** Complete the function `thread_percent`: the CPU
   percent of each thread from two readings of `process.threads()`. Run
   `python profile_reader.py --check`. The script prints
   `Task D1: complete`.

2. **The live stream (5 min).** Start MediaMTX again in terminal 1. In
   terminal 2:

   ```bash
   python profile_reader.py threads rtsp://localhost:8554/cam --model $M --seconds 30
   ```

   This run reads the live stream with the newest-frame reader of Day 11:
   the decoding runs in a second thread with the name `Thread-N (_loop)`.
   The script prints one row each second (`*` marks the rows with the
   stream open), the mean CPU percent with the stream open, the peak RSS,
   and the CPU percent of each thread.

   During the run, open a third terminal and run `top -b -n 1 | head -15`.
   Write the `%CPU` of `mediamtx`.

   Fill the table of Part D. Answer questions 5 and 6.

## Questions

1. Which frame is the slowest, and why is it slow? (Look at the first 5
   frames and at the warm-up of the reader.)
2. How much of the detect step is outside the three steps that the package
   reports? Which work is it?
3. Which rows of the `tottime` table are a cost of the start? Divide the
   per-frame rows by `ncalls`: do they agree with the median of Part A?
4. Name the line that costs the most time in each frame. Is it the hot spot
   of Part B? Can a faster drawing make the reader faster?
5. The reader thread decodes the stream. Which part of the CPU does it use?
   Why does `cProfile` of Part B show the decoding, and why would it not
   show it in this run?
6. Compare the sum of the threads with the CPU percent of the process.
   Explain the difference with the number of threads seen and alive.

## Check criterion

The instructor checks this at the end of the lab:

- [ ] `profile_reader.py --check` prints `complete` for tasks A1 and D1.
- [ ] Part A names the slowest frame and gives the time outside the three
      steps of the package.
- [ ] Part B separates the cost of the start from the cost of each frame,
      and gives the cost of `cProfile` as a change of the frame rate.
- [ ] Part C names the line with the most time in each frame.
- [ ] Part D gives the CPU of the process and of the reader thread, and
      explains why the sum of the threads differs from the process.
- [ ] The Decision Log names one decision, one number, and one trade-off.

## Decision Log

Write about 100 words. State one design decision, give your measured
numbers, and name the trade-off.

Question of this lab: the reader must process 15 frames each second on the
Raspberry Pi. Which change do your profiles support first, and which number
of which tool shows it?

## Common problems

| Problem | Cause | Fix |
|---|---|---|
| `Task C1: not complete`, then `stopped with status 1` | Task C1 of Day 11 is not complete | Add `--day11 ../../day11/solutions` to the command. |
| `No module named line_profiler` | The package is not in the active environment | `source ~/yolo/bin/activate`, then `pip install line_profiler`. |
| `ERROR: cannot open the stream` | MediaMTX does not run, or the camera is not ready | Start MediaMTX in terminal 1 and wait for `stream is available and online`. |
| `ffmpeg` stops with `Connection refused` | MediaMTX does not run | Start MediaMTX first. |
| The lines with the clip end with `behind -5.0 s` | The clip is a file, not a live stream | Ignore this value. It has a meaning only for a live stream. |
| `ERROR: no file stream_detect.py` | The Day 11 folder is not at `~/edgeai/day11` | Copy it with `scp -r day11 edge@pi-NN.local:~/edgeai/`, or give the folder with `--day11`. |
| `the model ... does not exist` | The model of Day 8 is not on the board | Copy `models/cupbottle_320_ncnn_model` from the laptop with `scp -r`, or ask the instructor. |
| The output of `lines` is long | `main` has many lines | Read `reader_lines.txt` with `less` and look for `Function: run`. |

## Credits

This lab adapts material from these sources:

- *Machine Learning Systems* by Vijay Janapa Reddi and contributors
  (mlsysbook.ai, CC BY-NC-SA 4.0), Volume I, chapter 12: the top-down
  profiling workflow.
- The chapter "LiteRT-LM" of "Edge AI Engineering: Raspberry Pi" by Marcelo
  Rovai (github.com/Mjrovai/EdgeML_Made_Ease_ebook, GPL-3.0): a timer with
  `time.perf_counter()` around a generation.
- The documentation of the Python profilers (docs.python.org, PSF License),
  of `line_profiler` (github.com/pyutils/line_profiler, BSD-3-Clause), and of
  `psutil` (github.com/giampaolo/psutil, BSD-3-Clause): the columns of the outputs
  and the calls of the scripts.
