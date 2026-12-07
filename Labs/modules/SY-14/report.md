# SY-14 lab report

Group:

Names:

Date:

Raspberry Pi (number of the board):

Model file of the detector:

## Part A: the board at rest

| Value | Tool | Your value |
|---|---|---|
| Load average, 1, 5, and 15 min | `uptime` | |
| `available` | `free -h` | |
| `buff/cache` | `free -h` | |
| `r` (last line) | `vmstat 1 5` | |
| `us` and `id` (last line) | `vmstat 1 5` | |
| Governor | `scaling_governor` | |
| Clock of the cores, MHz | `vcgencmd measure_clock arm` | |
| Temperature, degrees C | `vcgencmd measure_temp` | |
| Is `/usr/bin/time` on the card? | `ls -l /usr/bin/time` | |

## Part B: the detector under the tools

| Value | Tool | 4 threads | 1 thread |
|---|---|---|---|
| Full core bars | `htop` | | |
| Threads above 50 percent | `htop` with `H` | | |
| `RES` of the detector, MB | `htop` | | |
| `%CPU` of the detector | `top`, window 3 s | | |
| `%CPU` of the detector | `ps` | | |
| `r` | `vmstat 1 6` | | |
| `us`, `sy`, `wa` | `vmstat 1 6` | | |
| `cs` | `vmstat 1 6` | | |
| `available` | `free -h` | | |
| Clock of the cores, MHz | `vcgencmd measure_clock arm` | | |
| Temperature, degrees C | `vcgencmd measure_temp` | | |
| Frame rate | `bench_detect.py` | from Part D: | |

Questions:

1. The `%CPU` of `top` and the `%CPU` of `ps` are different. Which one is
   the load now, and why is the other one lower?

2. With 4 threads, how many cores are busy on average (`%CPU` / 100)? Why
   is the value lower than 4? Name the steps of the detector that run on
   one thread.

3. Did the clock or the temperature change between Part A and Part B? Is
   the board throttled?

## Part C: read the counters in Python (tasks C1 and C2)

`python3 proc_watch.py --check` prints:

| Value | `proc_watch.py` | `top` or `vmstat` (Part B) |
|---|---|---|
| Mean CPU percent of the detector | | |
| Mean busy cores | | |
| `us` | | |
| `sy` | | |
| `id` | | |
| `wa` | | |

Why can the two columns differ by some percent, even for the same program?

## Part D: the totals of one command

| Value of `/usr/bin/time -v` | Cold start | Warm start |
|---|---|---|
| Elapsed (wall clock) time, s | | |
| User time, s | | |
| System time, s | | |
| Busy cores: (user + system) / elapsed | | |
| Maximum resident set size, MB | | |
| Major page faults | | |
| Voluntary context switches | | |
| Frame rate printed by the script | | |

Match table: for each number of the Day 9 report, the program or the tool
that gives it, and its window.

| Number of the Day 9 report | Program or tool | Window |
|---|---|---|
| Median latency | | |
| 95th percentile latency | | |
| Peak RAM | | |
| Busy cores | | |
| Temperature | | |
| Throttle state | | |

Questions:

1. Why does the cold start have more major page faults than the warm start?
   Which step of the program reads the files?

2. Compare the maximum resident set size of Part D with the `RES` of
   `htop` in Part B. Which one is larger, and why?

3. Which numbers of the Day 9 report can no system tool give? Why?

## Decision Log

The detector must share the board with an MQTT client and a logger. How
many threads do you give the detector, and which number of your tools
decides it? About 100 words: one decision, your numbers, one trade-off.
