# SY-14 lab report: example answers

This example gives the form of each answer and the reasoning. The values of
your board differ: measure them in the lab. The line under each question
says what a complete answer contains.

## Part A: the board at rest

A board at rest has a load below 0.5, `id` near 100, and `r` at 0 or 1.
`available` is near the total memory minus a few hundred MB. With the governor
`ondemand`, the clock is at its lowest value, 1.5 GHz.

## Part B: the detector under the tools

Question 1. `top` gives the load now: the CPU time of the last 3 s divided
by 3 s. `ps` divides the whole CPU time of the process by its whole life.
The life of the detector includes the import of the packages and the load
of the model, when the threads did not compute, so the value of `ps` is
lower.

Question 2. A complete answer gives the value, for example `%CPU` of 250
gives 2.5 busy cores. LiteRT computes with 4 threads only during the
inference. The capture of the frame, the pre-processing, and the
post-processing run on the Python thread alone, and the 3 worker threads
then sleep. This is the law of Amdahl of Day 7, Part 1. With 1 thread, the
value is near 100.

Question 3. A complete answer gives the clock and the temperature of Part A
and of Part B. Under load, the governor raises the clock to its highest
value. The board throttles only if the clock under load is lower than that
value and the temperature is near 80 degrees C, or if `vcgencmd
get_throttled` does not print `0x0`.

## Part C: read the counters in Python

The two tools read the same counters, but at other moments and with other
windows: `proc_watch.py` reads each second, `top` every 3 s, and the
detector changes its load between the frames. A difference of a few percent
is normal. A difference of a factor of 4 shows an error in Task C1, for
example a division by the number of cores.

## Part D: the totals of one command

Question 1. Before the cold start, the command `drop_caches` removed the
files from the cache of the kernel. The import of the Python packages and
the load of the model read their files from the microSD card: each page
that comes from the card is a major page fault. In the warm start, the
pages are in the cache, and the program reads them from the RAM.

Question 2. The maximum of `/usr/bin/time` is usually equal to or larger
than the `RES` of `htop`. It is the peak of the whole command, with the
import and the load of the model. `htop` shows the value at one moment.

Question 3. The median and the 95th percentile of the latency, and the
frame rate. The windows of the tools are 1 s or longer, and one inference
needs some tens of ms. Only a clock in the program around each inference
gives the distribution of the latency.

Match table:

| Number of the Day 9 report | Program or tool | Window |
|---|---|---|
| Median latency | The clock of the program around each inference | one inference |
| 95th percentile latency | The clock of the program around each inference | one inference |
| Peak RAM | `VmHWM` of the program; `RES` in `htop`; the maximum of `/usr/bin/time` | the life of the process; 1.5 s; the whole command |
| Busy cores | `%CPU` / 100 of `top`; `(user + system) / elapsed` of `/usr/bin/time` | 3 s; the whole command |
| Temperature | `vcgencmd measure_temp` | one reading |
| Throttle state | `vcgencmd get_throttled` | since the start of the board |

## Decision Log

A complete answer gives a thread count, for example 3, and the numbers that
decide it: the busy cores of the detector with 4 threads and with 1 thread,
the `r` of `vmstat` with 4 threads, and the frame rate of both runs. If 4
threads give `r` above 4, the MQTT client and the logger wait for a core,
and their messages arrive late. The trade-off: fewer threads give a lower
frame rate, but they leave one core for the other programs.
