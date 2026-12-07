# SY-14 lab: Linux performance tools on the Raspberry Pi

**Goal.** You run the detector of Day 8 on the Raspberry Pi 5 and read it
with the tools of the system at the same time: `uptime`, `top`, `htop`,
`ps`, `free`, `vmstat`, `/usr/bin/time`, and `vcgencmd`. Then you say which
tool gives which number of a benchmark report.

**Deliverable.** The file `report.md` with the tables of Parts A to D, the
answers of the questions, and the Decision Log.

**Time.** 45 minutes of work.

| Part | Content | Time |
|---|---|---|
| A | The board at rest: the reference values | 10 min |
| B | The detector under the tools, with 4 threads and with 1 thread | 15 min |
| C | Read the counters of the kernel in Python: tasks C1 and C2 | 10 min |
| D | The totals of one command, and the match with the Day 9 report | 10 min |

## Hardware

| Item | Number for each group | Note |
|---|---|---|
| Raspberry Pi 5 (8 GB) with the active cooler and the camera | 1 | With the microSD card of the course and the folder `~/edgeai/day08/` of Day 8 |
| Power supply for the Raspberry Pi 5 | 1 | 27 W, USB-C |
| Laptop | 1 | In the same network as the Raspberry Pi |

## Software

| Tool | Version | Note |
|---|---|---|
| Raspberry Pi OS (64-bit) with the environment `~/yolo` | the card of the course | `Labs/hardware/HW-04/` prepares the card. |
| `htop`, `procps` (`top`, `ps`, `free`, `vmstat`, `uptime`), `vcgencmd` | the versions of the card | On the card of the course |
| `time` (the program `/usr/bin/time`) | the version of the card | If the file `/usr/bin/time` is not there: `sudo apt install time` |
| Python | 3.8 or later | `proc_watch.py` needs no package |
| SSH client on the laptop | no version | Two terminals: one for the detector, one for the tools |

Open **two SSH terminals** to the Raspberry Pi. Terminal 1 runs the
detector. Terminal 2 runs the tools. `NN` is the number of your group.

## Files

| File | Content |
|---|---|
| `report.md` | The report to hand in. Fill it during the lab. |
| `proc_watch.py` | Part C. Reads the counters of the kernel for one process. **Tasks C1 and C2** are in this file. |
| `solutions/proc_watch.py` | The script with both tasks complete |
| `solutions/report_example.md` | An example report with the form of each answer |

The detector is the Day 8 script `Labs/day08/pi/bench_detect.py` with your
model `models/cupbottle_320.tflite`, in the folder `~/edgeai/day08/` of the
Raspberry Pi. If you did not complete Task D1 of Day 8, use
`Labs/day08/solutions/pi/bench_detect.py` in its place: in the commands of
Parts B and D, write "solutions/pi" in place of "pi".

## Steps

Write each result in `report.md` when you get it.

### Before the lab

On the laptop, in the folder `Labs/`:

```bash
scp -r modules/SY-14 edge@pi-NN.local:~/edgeai/
ssh edge@pi-NN.local          # terminal 1
ssh edge@pi-NN.local          # terminal 2, in a second window
```

### Part A: the board at rest (10 min)

1. Close each other program on the Raspberry Pi. In terminal 2:

   ```bash
   uptime
   free -h
   vmstat 1 5
   cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
   vcgencmd measure_clock arm
   vcgencmd measure_temp
   ls -l /usr/bin/time
   ```

2. Fill the table of Part A in the report: the three numbers of the load,
   `available` and `buff/cache` of `free`, the columns `r`, `us`, and `id`
   of the last line of `vmstat`, the governor, the clock in MHz, and the
   temperature.

   The first line of `vmstat` is the mean since the start of the board.
   Use the last line.

### Part B: the detector under the tools (15 min)

1. **Start the detector (2 min).** In terminal 1:

   ```bash
   cd ~/edgeai/day08
   source ~/yolo/bin/activate
   python pi/bench_detect.py --models models/cupbottle_320.tflite \
       --frames 3000 --threads 4
   ```

   The run needs several minutes. Do steps 2 to 4 during the run.

2. **`htop` (4 min).** In terminal 2, start `htop`. Press `F4` and type
   `python` to keep only the Python processes. Press `H` to show the
   threads. Write in the report:

   - the number of core bars that are full most of the time,
   - the `RES` of the detector process in MB (the line with the largest
     `RES`),
   - the number of threads with more than 50 percent `CPU%`.

   Press `q` to quit.

3. **`top`, `vmstat`, `free`, `vcgencmd` (5 min).** In terminal 2:

   ```bash
   PID=$(pgrep -f bench_detect | head -1); echo $PID
   top -b -n 2 -d 3 -p $PID | tail -2
   ps -p $PID -o pid,pcpu,rss,etime,time,comm
   vmstat 1 6
   free -h
   vcgencmd measure_clock arm; vcgencmd measure_temp
   ```

   Write in the report the `%CPU` of `top`, the `%CPU` of `ps`, the
   columns `r`, `us`, `sy`, `wa`, and `cs` of the last line of `vmstat`,
   `available` of `free`, the clock, and the temperature.

   `top -b -n 2` prints two screens. The second screen uses a window of
   3 s. Use the last line.

4. **One thread (4 min).** In terminal 1, stop the detector with `Ctrl+C`.
   Start it again with `--threads 1` and `--frames 300`, and repeat step 3
   in terminal 2. Fill the second column of the table. At the end, the
   script prints the frame rate: write it in the report. The frame rate
   with 4 threads comes from the warm run of Part D.

### Part C: read the counters in Python (10 min)

1. **Tasks C1 and C2 (6 min).** In terminal 2, open `proc_watch.py` with
   `nano`:

   ```bash
   cd ~/edgeai/SY-14
   nano proc_watch.py
   ```

   - **Task C1.** Complete `cpu_percent` at the mark `TODO (student)`: the
     CPU percent of one process from two readings of its counter.
   - **Task C2.** Complete `cpu_split` at the mark `TODO (student)`: the
     shares `us`, `sy`, `id`, and `wa` of the whole system, as in
     `vmstat`.

   Check both tasks:

   ```bash
   python3 proc_watch.py --check
   ```

   You see `Task C1: complete` and `Task C2: complete`.

2. **Compare with `top` (4 min).** Start the detector with 4 threads again
   in terminal 1 (step 1 of Part B). In terminal 2:

   ```bash
   python3 proc_watch.py $(pgrep -f bench_detect | head -1) --count 15 --csv watch.csv
   ```

   The script prints one line each second, and at the end the mean CPU
   percent and the mean of the busy cores. Write the mean, and one line of
   `us`, `sy`, `id`, and `wa`, in the report. Compare with your values of
   `top` and `vmstat` in Part B.

   Stop the detector with `Ctrl+C`.

### Part D: the totals of one command (10 min)

1. **A cold start (4 min).** Remove the files from the cache of the
   kernel, then measure one short run. In terminal 1:

   ```bash
   sync; echo 3 | sudo tee /proc/sys/vm/drop_caches
   /usr/bin/time -v -o time_cold.txt python pi/bench_detect.py \
       --models models/cupbottle_320.tflite --frames 100 --threads 4
   ```

2. **A warm start (3 min).** Run the same command again at once, with
   `-o time_warm.txt`. The files are now in the cache.

3. **Read the totals.** `cat time_cold.txt time_warm.txt`. Fill the table
   of Part D: the elapsed time, the user time, the system time, the mean
   of the busy cores `(user + system) / elapsed`, the maximum resident set
   size in MB, the major page faults, and the voluntary context switches.

4. **The match (3 min).** Fill the match table of the report: for each
   number of the Day 9 report, write the program or the tool that gives
   it, with its window. Answer the three questions.

## Check criterion

The instructor checks this at the end of the lab:

- [ ] Part A has the reference values of the board at rest.
- [ ] Part B has the values for 4 threads and for 1 thread, with the tool
      of each value.
- [ ] `proc_watch.py --check` prints `complete` for tasks C1 and C2, and the
      report compares its mean CPU percent with `top`.
- [ ] Part D has a cold and a warm run, and the report explains the
      difference of the major page faults.
- [ ] The match table names a source for each number of the Day 9 report,
      and it says which numbers no system tool gives.
- [ ] The Decision Log names one decision, one number, and one trade-off.

## Decision Log

Write about 100 words. State one design decision, give your measured
numbers, and name the trade-off.

Question of this lab: the detector must share the board with an MQTT
client and a logger. How many threads do you give the detector, and which
number of your tools decides it?

## Common problems

| Problem | Cause | Fix |
|---|---|---|
| `pgrep -f bench_detect` prints nothing | The detector is not running, or it stopped with an error | Look at terminal 1. Start the detector again. |
| `pgrep` prints two numbers | A second copy of the detector runs | `pkill -f bench_detect`, then start one copy. The commands use the first number. |
| `/usr/bin/time: No such file or directory` | The package `time` is not on the card. `time` of the shell is not the same program. | `sudo apt install time`, or ask the instructor. |
| The detector prints `Task D1: not complete` | The task of Day 8 is not complete | Use the Day 8 solution `Labs/day08/solutions/pi/bench_detect.py`. |
| `models/cupbottle_320.tflite not found` | The model of Day 8 is not on the board | Copy it from the laptop with `scp`, or ask the instructor for the file of the shared folder. |
| `vcgencmd: command not found` | The command runs on a computer that is not a Raspberry Pi | Run the commands on the Raspberry Pi, in the SSH terminal. |
| `sudo tee` asks for a password | The user `edge` needs its password for `sudo` | Ask the instructor for the password. |
| `htop` shows many threads with 0 percent | The libraries start idle threads | Count only the threads with a high `CPU%`. |
| `top` shows the `%CPU` of all cores at 100 | The mode of `top` divides by the cores | Press `I` in `top` to switch the mode. |

## Credits

This lab adapts material from these sources:

- The chapter "Setup" of "Edge AI Engineering: Raspberry Pi" by Marcelo
  Rovai (github.com/Mjrovai/EdgeML_Made_Ease_ebook, GPL-3.0): `htop`, the
  swap of Raspberry Pi OS, and the temperature with `vcgencmd` and `watch`.
- The guide mtp-rasp of the repository EdgeML-with-Raspberry-Pi by Marcelo
  Rovai (github.com/Mjrovai/EdgeML-with-Raspberry-Pi, GPL-3.0): `free -h`
  and the column `buff/cache` during a benchmark.
- Class 2 of the course IESTI05 Edge AI by Marcelo Rovai, UNIFEI
  (github.com/Mjrovai/UNIFEI-IESTI05-EDGE_AI, MIT): `ps aux`, `top`,
  `htop`, `free -h`, and `uptime`.
