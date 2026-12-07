# SY-15 lab report

Group:

Names:

Date:

Raspberry Pi (number of the board):

Model file of the detector:

Frames in the clip (the line `Step detect, ... frames`):

## Part A: a fixed clip and a timer

| Value | Your value |
|---|---|
| `Task A1` of `--check` | |
| Median of the detect step, ms | |
| 95th percentile, ms | |
| Slowest frame: number and time, ms | |
| First 5 frames, ms | |
| Model time of the package (three steps), median, ms | |
| Outside the three steps, median, ms and percent | |
| Processed frame rate (`RESULT` line), frames/s | |

Question 1 (the slowest frame):

Question 2 (the time outside the three steps):

## Part B: the time of each function

| Function | `ncalls` | `tottime`, s | Time of one call, ms | Start or each frame? |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |

| Value | Your value |
|---|---|
| `cumtime` of `run` divided by its `ncalls`, ms | |
| `tottime` of `read` of `cv2.VideoCapture` divided by its `ncalls`, ms | |
| Processed frame rate with `cProfile`, frames/s | |
| Processed frame rate of Part A, frames/s | |

Question 3 (the start and each frame):

## Part C: the time of each line

| Function | Line | `% Time` |
|---|---|---|
| `run` | the model: `detector.detect(...)` | |
| `run` | the drawing: `result.plot()` | |
| `main` | `load_detector(args)` | |
| `main` | `reader.take()` | |
| `main` | `detect(frame)` | |

Question 4 (the line with the most time):

## Part D: the process and its threads

| Value | Your value |
|---|---|
| `Task D1` of `--check` | |
| Mean CPU percent with the stream open | |
| Peak RSS, MB | |
| Thread with the most CPU: name and percent | |
| Second thread: name and percent | |
| Third thread: name and percent | |
| Reader thread `Thread-N (_loop)`: percent | |
| Sum of the threads, percent | |
| Threads seen in the window, and alive at the end | |
| `%CPU` of `mediamtx` in `top` | |

Question 5 (the reader thread):

Question 6 (the sum of the threads):

## Decision Log

The reader must process 15 frames each second on the Raspberry Pi. Which
change do your profiles support first, and which number of which tool
shows it? (about 100 words: one decision, your numbers, one trade-off)
