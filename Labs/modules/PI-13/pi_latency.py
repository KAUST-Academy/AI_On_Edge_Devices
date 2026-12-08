#!/usr/bin/env python3
"""Module PI-13 lab, section 10: latency of LiteRT files.

Run on: the Raspberry Pi 5, in the environment ~/tflite_env. The script also
        runs on a laptop with the packages ai-edge-litert and numpy.
Use:    python pi_latency.py *.tflite
        python pi_latency.py baseline.tflite small_int8.tflite --runs 200

For each file, the script measures one inference with 1 thread and with
4 threads. It follows the timing protocol of the course: warm-up runs that
are not counted, N timed runs, the median, and one fixed input. The input is
a random image with the shape and the type of the model input. The latency
of these models does not depend on the content of the image.
"""
import argparse
import os
import platform
import statistics
import time

import numpy as np
from ai_edge_litert.interpreter import Interpreter


def median_us(run, runs, warmup):
    """Return the median time of one call of run(), in microseconds."""
    for _ in range(warmup):
        run()
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        run()
        times.append(time.perf_counter() - start)
    return 1e6 * statistics.median(times)


def measure(path, threads, runs, warmup):
    interpreter = Interpreter(model_path=path, num_threads=threads)
    interpreter.allocate_tensors()
    detail = interpreter.get_input_details()[0]
    rng = np.random.default_rng(0)
    if detail["dtype"] == np.int8:
        data = rng.integers(-128, 128, size=detail["shape"], dtype=np.int8)
    else:
        data = rng.random(detail["shape"], dtype=np.float32)

    def run():
        interpreter.set_tensor(detail["index"], data)
        interpreter.invoke()

    return median_us(run, runs, warmup), np.dtype(detail["dtype"]).name


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("files", nargs="+", help="LiteRT files (.tflite)")
    parser.add_argument("--runs", type=int, default=100, help="timed runs (default 100)")
    parser.add_argument("--warmup", type=int, default=5, help="warm-up runs (default 5)")
    args = parser.parse_args()

    print(f"machine {platform.machine()}, {os.cpu_count()} cores, "
          f"{args.warmup} warm-up runs, {args.runs} timed runs, median")
    print("%-26s %8s %7s %12s %12s" % ("file", "bytes", "input", "1 thread us", "4 threads us"))
    for path in args.files:
        one, dtype = measure(path, 1, args.runs, args.warmup)
        four, _ = measure(path, 4, args.runs, args.warmup)
        print("%-26s %8d %7s %12.0f %12.0f"
              % (os.path.basename(path), os.path.getsize(path), dtype, one, four))


if __name__ == "__main__":
    main()
