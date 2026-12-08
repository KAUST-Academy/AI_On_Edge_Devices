# PI-13 lab report: example

This is the example of the report of the PI-13 lab. Every number of the
PyTorch rows comes from one run of `solutions/pytorch_compression.ipynb` on
an x86 processor. The Keras rows come from the example report of the Day 6
lab. Your own run gives other latencies, and it can give other accuracies.

Group: g07

Names: student one, student two

Date: 2026-12-08

Laptop (processor): Intel Xeon E5-2680 v3

Versions:

| Tool | Version |
|---|---|
| Python | 3.10.12 |
| `torch` | 2.13.0 |
| `onnxruntime` | 1.23.2 |

## Part A: the baseline in two files

| Item | PyTorch (this lab) | Keras (your Day 6 report) |
|---|---|---|
| Parameters | 23 946 | 23 946 |
| LiteRT file in bytes | 99 984 | 99 320 |
| Accuracy in percent | 88.94 | 89.1 |

ONNX file of the PyTorch baseline, in bytes: 98 517

The operator of the LiteRT file for the first convolution:
`DEPTHWISE_CONV_2D`. The first convolution has one input channel, so each
filter sees one channel only, as in a depthwise convolution.

## Part B: post-training quantization with PT2E (task 1)

| Item | Your result |
|---|---|
| Accuracy of the `int8` model in PyTorch, in percent | 88.92 |
| Number of `quantize_per_tensor` nodes | 9 |
| Number of `dequantize_per_channel` nodes | 4 |

Answers of section 3:

1. The four `dequantize_per_channel` nodes belong to the four weight
   tensors: the three convolutions and the linear layer. Each weight has one
   scale for each output channel.
2. No. The graph goes from `conv2d` to `relu` and then to a quantize node.
   The runtime runs the convolution and the ReLU as one `int8` kernel, so
   the output of the convolution is never stored in `int8` before the ReLU.

Section 4:

| ONNX file | Your prediction | Bytes |
|---|---|---|
| `baseline.onnx` (`float32`) | not necessary | 98 517 |
| `baseline_int8.onnx` (`fold_quantize=True`) | not necessary | 32 749 |
| `baseline_int8_nofold.onnx` (`fold_quantize=False`) | smaller | 105 070 |

Answers of section 4:

1. The file keeps the `float32` weights, and it adds a quantize node, a
   dequantize node, and the scales of each channel in front of each weight.
   The weights are not smaller, and the graph has more nodes.
2. The code -128 is the input 0.0. The code 127 is the input
   255 x 0.00392 = 1.0, the brightest pixel.

## Part C: pruning (tasks 2, 3, and 4)

The layer that loses the largest share of its weights at a sparsity of
80 percent: the third convolution (layer 6), with 83.5 percent of zeros. The
first convolution loses only 38.9 percent.

| Question | Your prediction | Result |
|---|---|---|
| Accuracy at a sparsity of 80 percent, before the fine-tuning | 40 | 10.66 |
| Accuracy at a sparsity of 80 percent, after the fine-tuning | 86 | 85.50 |
| Accuracy of the model 8-16-32, before the fine-tuning | 30 | 12.20 |
| Accuracy of the model 8-16-32, after the fine-tuning | 85 | 84.41 |

| Model | LiteRT file in bytes | After gzip |
|---|---|---|
| `float32` | 99 984 | 91 472 |
| `sparse 0.8` | 99 984 | 28 948 |

The number that a microcontroller sees in its flash, and why: 99 984 bytes.
The interpreter reads the model file in place from the flash, and it cannot
read a gzip file. The zeros are still stored as `float32` values.

## Part D: the table of section 9

| Model | Parameters | Weights not 0 | ONNX bytes | LiteRT bytes | LiteRT after gzip | Accuracy PyTorch | Accuracy LiteRT | Latency in us |
|---|---|---|---|---|---|---|---|---|
| float32 | 23946 | 23824 | 98517 | 99984 | 91472 | 88.94 | 88.94 | 76 |
| int8 | 23946 | 23824 | 32749 | 32816 | 25070 | 88.92 | 88.92 | 118 |
| sparse 0.8 | 23946 | 4765 | 98517 | 99984 | 28948 | 85.50 | 85.50 | 68 |
| 8-16-32 | 6218 | 6152 | 27601 | 29072 | 24833 | 84.41 | 84.41 | 30 |
| sparse 0.8 int8 | 23946 | 4765 | 32749 | 32816 | 11179 | 85.45 | 85.48 | 108 |
| 8-16-32 int8 | 6218 | 6152 | 14564 | 13576 | 8407 | 84.18 | 84.17 | 48 |

The 8-16-32 row of your Day 6 report (Keras), for question 2:

| Model | Parameters | LiteRT bytes | Accuracy |
|---|---|---|---|
| 8-16-32 (Keras) | 6218 | 28 408 | 85.6 |

Section 10 is optional. This group did not do it.

## Questions

1. The model `8-16-32 int8`: 13 576 bytes and 84.17 percent in LiteRT. It is
   7.4 times smaller than the `float32` baseline and loses 4.8 points.
2. The difference is 1.2 points (84.41 against 85.6), a little more than one
   point. The two paths start from two different trainings with different
   random weights, and the fine-tuning sees the images in a different order.
   One run of each path cannot separate the tools from the noise of the
   training.
3. Slower: 118 us against 76 us for the baseline, and 48 us against 30 us for
   the model 8-16-32. The `int8` kernels of LiteRT are tuned for Arm. The
   size gain holds on every processor, but the speed must be measured on the
   board.

## Decision Log

We deploy the model `8-16-32 int8` on the XIAOML Kit. Its LiteRT file has
13 576 bytes, the only file of our table under the budget of 20 KB. The
`int8` baseline keeps 88.92 percent, but its file has 32 816 bytes. The
unstructured model is no option: its file keeps 32 816 bytes in `int8`,
because the zeros are stored. The trade-off: we lose 4.8 points of accuracy
(84.17 against 88.94 percent) to get a file that is 7.4 times smaller. The
next step is a measurement of the latency of this file on the kit.
