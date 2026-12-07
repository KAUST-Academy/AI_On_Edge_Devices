# SY-15 lab report: example answers

This example gives the form of each answer and the reasoning. The values of
your board differ: measure them in the lab. The numbers in this example are
example values of this course for the detector YOLO11n with NCNN at 640.
Each answer ends with what a complete answer contains.

## Part A: a fixed clip and a timer

Question 1. In the example run, the median is 124.6 ms and the maximum is
192.1 ms at frame 183. Frames 183 and 184 (192.1 and 179.8 ms) are slow in
the model time of the package too (190.0 and 177.9 ms): the inference
itself was slow, so look at the load of the board during the run. Frame 1
is slow for another reason: 156.8 ms, but the package reports 124.8 ms, so
32 ms are outside the three steps. The reader warms up the model with 3
runs on an empty frame. An empty frame has no boxes, so frame 1 runs the
code that draws boxes for the first time. A complete answer names the
slowest frame, gives its time and the median, and says whether the extra
time is inside or outside the model. A better warm-up uses a real frame.

Question 2. The package reports three steps: preprocess, inference, and
postprocess. In the example run, the detect step takes a median of 1.4 ms
more than these three steps: 1 percent of the step. The work outside is
the drawing of the boxes (`result.plot()`) and the objects of the package
around the result. A complete answer gives the time in ms and in percent,
and names the drawing.

## Part B: the time of each function

Question 3. The cost of the start: `marshal.loads`, `exec`, and
`_imp.create_dynamic`. Python loads the modules of the packages one time.
In the example run, `exec` has a total time of 4.3 s. The cost of each
frame: the line of the NCNN backend that calls the library (22.8 s for 188
calls: 121 ms), `read` of `cv2.VideoCapture` (0.43 s for 186 calls:
2.3 ms), and the suppression. The `cumtime` of `run` divided by its calls
is 141 ms, more than the median of Part A (124.6 ms). The mean includes the
slow frames, and `cProfile` adds work at each call. The processed frame
rate is 7.7 frames/s with and without `cProfile`: the detector makes few
Python calls for each frame. A complete answer gives the rows with their
time of one call, compares `run` with Part A, and gives the two frame
rates.

## Part C: the time of each line

Question 4. In the example run, the model line of `run` has 98.9 percent of
the step, and the drawing line 1.1 percent. In the loop of `main`,
`detect(frame)` has 80.7 percent, `reader.take()` (the decoding) 1.5
percent, and `load_detector(args)` 17.7 percent. The load happens one
time: in a longer run its share goes down. The model is the place that
costs the most time in each frame, the same place as the hot spot of
Part B. A faster drawing cannot make this reader faster: it saves at most
1.1 percent.

## Part D: the process and its threads

Question 5. In the example run, the thread `Thread-2 (_loop)` uses 3.6
percent: it decodes each H.264 frame of the stream, also the frames that
the detector skips. In Part B, `--in-order` decodes in the main thread, so
`cProfile` records `read`. In Part D, the newest-frame reader decodes in a
second thread, and `cProfile` records only the thread that starts it. A
complete answer gives the percent and names both reasons.

Question 6. In the example run, the process uses 221 percent (2.2 busy
cores), and the sum of the threads is 148 percent. 99 threads appeared in
the window, and 21 were alive at the end: the runtime starts and ends
short threads during the run. A thread that ends between two readings of
`psutil` takes its CPU time with it, but the kernel adds that time to the
process. The process total is right, and the split of the threads misses
the short threads. A complete answer gives both numbers and the number of
threads seen and alive.

## Decision Log

Example answer for the example run, with 7.7 frames each second and a
median detect step of 124.6 ms: the profiles support a smaller or faster
model first, not a change of the Python code. `line_profiler` gives 98.9
percent of the detect step to the model line, and `cProfile` gives 22.8 s
of 29.0 s to the call into NCNN. The decoding (2.3 ms) and the drawing
(1.4 ms) are small. For 15 frames each second, a frame has 66 ms, so the
model must become about two times faster: the model of Day 8 at 320 in
place of 640, or an `int8` model (Day 4). The trade-off is the accuracy: a
smaller input finds fewer small objects. Measure the new model with the
timer of Part A, without a profiler.
