# HW-03: Memory budget on the XIAO ESP32S3

Needed by: the Day 1 lab (model budgets), the Day 3 lab (measure), and the
Day 4 lab (float and int8 on the board).

## Files

| File | Content |
|---|---|
| `sketches/memory_report/memory_report.ino` | Prints the flash, the internal RAM, and the PSRAM. Needs no library. For Day 1. |
| `sketches/arena_report/arena_report.ino` | Loads a model, prints the arena use and the latency. The arena is in the internal RAM or in the PSRAM. For Days 3 and 4. |
| `sketches/arena_report/model.h` | The sine model of `HW-02`. Replace it with your model. |

## The three memories of the board

| Memory | Size | What it holds |
|---|---|---|
| Flash | 8 MB chip. The default partition gives 3 342 336 bytes to one sketch. | The program, the model weights (`model.h`), the constants |
| Internal RAM | 512 KB in the chip. The build tool reports a limit of 327 680 bytes for the data of a sketch. | The stack, the global variables, the heap, the tensor arena |
| PSRAM | 8 MB, external, active only with `OPI PSRAM` | Large buffers: images, audio, a large tensor arena |

## Method 1: the memory budget (Day 1)

1. Open `sketches/memory_report/memory_report.ino`.
2. Set `Tools` > `PSRAM` > `Disabled`. Upload. Open the Serial Monitor at
   115200 baud.
3. Write down: free heap, largest block, sketch size.
4. Set `Tools` > `PSRAM` > `OPI PSRAM`. Upload again.
5. Write down the same values, and the free PSRAM.

The value "Largest block that malloc can give" is the budget for one tensor
arena in the internal RAM. It is smaller than the free heap, because the heap
has more than one region.

With `arduino-cli`:

```bash
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3:PSRAM=disabled sketches/memory_report
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3:PSRAM=opi sketches/memory_report
```

Add `--upload --port PORT` to upload.

## Method 2: the arena size of a model (Days 3 and 4)

1. Open `sketches/arena_report/arena_report.ino`. Put your `model.h` in the
   sketch folder (`Labs/hardware/HW-02/tflite_to_header.py` makes it).
2. Register the operators of your model in the sketch.
3. Set `kTensorArenaSize` to a large value, for example `64 * 1024`.
4. Upload with `PSRAM` > `Disabled`. Read "Arena used".
5. Set `kTensorArenaSize` to "Arena used", rounded up to the next multiple
   of 16. Upload. If `AllocateTensors()` fails, add 16 and try again.
6. Write down: model size (flash), smallest arena size, mean latency.
7. If the arena does not fit in the internal RAM: set `ARENA_IN_PSRAM` to 1,
   select `OPI PSRAM`, and upload. Write down the latency again.

Results to expect:

- The message `not enough memory for the arena` means that the arena is
  larger than the largest free block.
- The message `AllocateTensors() failed` means that the arena is smaller
  than the model needs.
- Predict the latency with the arena in the PSRAM before you measure it. The
  PSRAM is an external chip.
