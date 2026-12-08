# PI-13 lab report

Group:

Names:

Date:

Laptop (processor):

Versions:

| Tool | Version |
|---|---|
| Python | |
| `torch` | |
| `onnxruntime` | |

## Part A: the baseline in two files

| Item | PyTorch (this lab) | Keras (your Day 6 report) |
|---|---|---|
| Parameters | | |
| LiteRT file in bytes | | |
| Accuracy in percent | | |

ONNX file of the PyTorch baseline, in bytes:

The operator of the LiteRT file for the first convolution:

## Part B: post-training quantization with PT2E (task 1)

| Item | Your result |
|---|---|
| Accuracy of the `int8` model in PyTorch, in percent | |
| Number of `quantize_per_tensor` nodes | |
| Number of `dequantize_per_channel` nodes | |

Answers of section 3:

1. The `dequantize_per_channel` nodes belong to:
2. A quantize node between a convolution and its ReLU (yes or no), and what
   it tells you about the `int8` kernel:

Section 4:

| ONNX file | Your prediction | Bytes |
|---|---|---|
| `baseline.onnx` (`float32`) | not necessary | |
| `baseline_int8.onnx` (`fold_quantize=True`) | not necessary | |
| `baseline_int8_nofold.onnx` (`fold_quantize=False`) | | |

Answers of section 4:

1. Why the file with `fold_quantize=False` is larger than the `float32`
   file:
2. The input values that give the codes -128 and 127:

## Part C: pruning (tasks 2, 3, and 4)

The layer that loses the largest share of its weights at a sparsity of
80 percent:

| Question | Your prediction | Result |
|---|---|---|
| Accuracy at a sparsity of 80 percent, before the fine-tuning | | |
| Accuracy at a sparsity of 80 percent, after the fine-tuning | | |
| Accuracy of the model 8-16-32, before the fine-tuning | | |
| Accuracy of the model 8-16-32, after the fine-tuning | | |

| Model | LiteRT file in bytes | After gzip |
|---|---|---|
| `float32` | | |
| `sparse 0.8` | | |

The number that a microcontroller sees in its flash, and why:

## Part D: the table of section 9

Copy the table of the notebook here.

| Model | Parameters | Weights not 0 | ONNX bytes | LiteRT bytes | LiteRT after gzip | Accuracy PyTorch | Accuracy LiteRT | Latency in us |
|---|---|---|---|---|---|---|---|---|
| float32 | | | | | | | | |
| int8 | | | | | | | | |
| sparse 0.8 | | | | | | | | |
| 8-16-32 | | | | | | | | |
| sparse 0.8 int8 | | | | | | | | |
| 8-16-32 int8 | | | | | | | | |

The 8-16-32 row of your Day 6 report (Keras), for question 2:

| Model | Parameters | LiteRT bytes | Accuracy |
|---|---|---|---|
| 8-16-32 (Keras) | | | |

Optional, section 10: the latency on the Raspberry Pi with 1 thread, in
microseconds.

| File | Laptop | Raspberry Pi 5 |
|---|---|---|
| `baseline.tflite` | | |
| `baseline_int8.tflite` | | |
| `small.tflite` | | |
| `small_int8.tflite` | | |

## Questions

1. Which model has the smallest LiteRT file? Give its size and its accuracy.
2. Compare the row `8-16-32` with the 8-16-32 row of your Day 6 report. Is
   the difference of accuracy larger than one point? Give one reason why the
   two paths can give different numbers.
3. On the laptop, is the `int8` file faster or slower than the `float32`
   file? If you measured on the Raspberry Pi, give the answer there too.

## Decision Log

One decision, one number, one trade-off.

Question of this lab: your team trains in PyTorch, and the product is the
XIAOML Kit with 8 MB of flash and a model budget of 20 KB. Which model of your
table do you deploy, and which number of the table decides it?
