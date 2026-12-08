# PI-13 lab: quantization and pruning with PyTorch

**Goal.** You quantize and prune the CNN of Day 6 with the tools of PyTorch,
you export each model to ONNX and to LiteRT, and you compare the PyTorch path
with the Keras path of Days 4 and 6.

**Deliverable.** The table of section 9 of the notebook, copied into
`report.md`, the answers of the questions, and the Decision Log.

**Time.** 70 minutes of work.

| Part | Content | Time |
|---|---|---|
| A | The baseline in PyTorch, exported to ONNX and to LiteRT | 10 min |
| B | Post-training quantization with PT2E, the graph after the conversion, the export of the `int8` model | 20 min |
| C | Unstructured pruning with `torch.nn.utils.prune`, and structured pruning with a smaller model | 25 min |
| D | Prune, then quantize. The table of all models. The files on the Raspberry Pi (optional). | 15 min |

## Hardware

| Item | Number for each group | Note |
|---|---|---|
| Laptop | 1 | A CPU of any class. The notebook runs on the laptop. |
| Raspberry Pi 5 with the card of the course | 1, optional | Only for section 10: the latency of the LiteRT files on the board |

## Software

| Tool | Version | Note |
|---|---|---|
| Python | 3.10 or later | The notebook ran with Python 3.10.12 |
| The environment of the Day 7 lab (`~/day07_env`) | see `Labs/VERSIONS.md` | `torch`, `torchvision`, `onnx`, `onnxscript`, `onnxruntime`, `litert-torch`, `notebook`. `litert-torch` also installs `torchao` and `ai-edge-litert`. |
| `~/tflite_env` on the Raspberry Pi | the card of the course | Only for section 10. It has `ai-edge-litert` and `numpy`. |

The lab needs no new package. If you do not have the Day 7 environment, make
it with the steps of `Labs/day07/README.md` (2.3 GB on the disk).

The notebook takes the dataset Fashion-MNIST from the folder `fashion-mnist`
in `.keras/datasets/` of your home folder, where the Day 6 lab put it. If the
folder is not there, the notebook downloads the dataset into the
folder `downloads/` of the lab: about 30 MB.

## Files

| File | Content |
|---|---|
| `pytorch_compression.ipynb` | Parts A to D. The student notebook. It has four tasks. |
| `models/baseline.pt` | The weights of the trained CNN: 16, 32, and 64 filters, 23 946 parameters |
| `pi_latency.py` | Section 10: the latency of LiteRT files with 1 and 4 threads, on the Raspberry Pi |
| `report.md` | The report to hand in. Fill it during the lab. |
| `solutions/` | The notebook with all four tasks complete and with its output, and an example report |

The notebook writes the model files into the folder `models/`: 13 files of
10 KB to 110 KB.

## Steps

Write each result in `report.md` when you get it. Run all the commands from
the folder `Labs/modules/PI-13/`.

### Part A: the baseline in two files (10 min)

1. Start Jupyter in the environment of Day 7:

   ```bash
   ~/day07_env/bin/jupyter notebook pytorch_compression.ipynb
   ```

2. Run sections 0 and 1. Section 0 loads the data and the model and defines
   the functions of the lab. Section 1 exports the baseline to ONNX and to
   LiteRT and measures the two files.

3. Write the row `float32` in the report, and next to it the baseline row of
   your Day 6 report. Answer the question on the first convolution.

### Part B: post-training quantization with PT2E (20 min)

1. **Task 1.** Complete the function `ptq`: prepare the captured graph with
   the quantizer, run the 1000 calibration images through it in batches of
   100, and convert it.

   You see `Task 1: complete`, the nodes of the converted graph, and the
   accuracy of the `int8` model in PyTorch.

2. Run section 3. Answer its two questions in the report.

3. Write your prediction for the ONNX file with `fold_quantize=False`, then
   run section 4. Write the result and answer the two questions.

### Part C: pruning (25 min)

1. **Task 2.** Complete the function `prune_global` with one call of
   `prune.global_unstructured`.

   You see `Task 2: complete`, the tensors `weight_orig` and `weight_mask`,
   and the share of zeros in each layer.

2. Write your prediction for the accuracy before and after the fine-tuning,
   then run the next cell. The fine-tuning needs 15 to 60 seconds.

3. **Task 3.** Complete the function `make_permanent` with `prune.remove`.

   You see `Task 3: complete` and the row `sparse 0.8`. Write the two file
   sizes in the report.

4. **Task 4.** Complete the function `shrink`: copy the kept filters of each
   convolution and the kept columns of the linear layer into a smaller
   model.

   You see `Task 4: complete`, a difference of 0 when all filters stay, and
   6218 parameters for the model 8-16-32.

5. Write your prediction, then run the next cell. It fine-tunes the model
   8-16-32 and measures its files.

### Part D: prune, then quantize (15 min)

1. Run section 8. It quantizes the two pruned models with your function
   `ptq`.

2. Run section 9. Copy the table into the report and answer the three
   questions.

3. Optional, with a Raspberry Pi: follow section 10. Copy `pi_latency.py`
   and the LiteRT files to the board, and run

   ```bash
   python pi_latency.py *.tflite
   ```

   in `~/tflite_env`. The script uses the timing protocol of the course:
   5 warm-up runs that are not counted, 100 timed runs, the median. Write the
   column "1 thread" in the report.

## Check criterion

The instructor checks this at the end of the lab:

- [ ] The notebook prints `complete` for tasks 1, 2, 3, and 4.
- [ ] The table of the report has six rows: `float32`, `int8`,
      `sparse 0.8`, `8-16-32`, `sparse 0.8 int8`, and `8-16-32 int8`.
- [ ] Each row has the file sizes, the accuracy in PyTorch and in LiteRT,
      and the latency.
- [ ] The report has the Day 6 rows next to the PyTorch rows, and the
      questions have answers with numbers from your own run.
- [ ] The Decision Log names one decision, one number, and one trade-off.

## Decision Log

Write about 100 words. State one design decision, give your measured
numbers, and name the trade-off.

Question of this lab: your team trains in PyTorch, and the product is the
XIAOML Kit with 8 MB of flash and a model budget of 20 KB. Which model of your
table do you deploy, and which number of the table decides it?

## Common problems

| Problem | Cause | Fix |
|---|---|---|
| `No module named 'litert_torch'` or `No module named 'torchao'` | Jupyter does not use the environment of Day 7 | Start Jupyter with `~/day07_env/bin/jupyter notebook`. |
| The download of the dataset fails | The network of the room | Copy the folder `fashion-mnist` of another group into `.keras/datasets/` of your home folder. |
| `Guard failed: input.size()[0] == 1` | The graph has a static batch size, and the calibration gives 100 images | Use the function `capture`, which gives the batch a dynamic size. |
| `Task 1` stays `not complete`, and the accuracy is about 89 percent | The function returns the prepared graph, not the converted graph | Return `convert_pt2e(prepared, fold_quantize=fold_quantize)`. |
| The conversion to LiteRT stops with `uniform_dequantize ... got 'tensor<...xi8>'` | The converter received a model with `fold_quantize=True` | Give the converter the model with `fold_quantize=False`. The function `save_files` does this with its argument `litert_model`. |
| `Task 2` says 0 percent of zeros | The function prunes a list that is not used, or it returns the input model | Prune the copy `pruned`, and return it. |
| `Task 3` stays `not complete` | `prune.remove` was called on a module with no mask, or on `weight_orig` | Call `prune.remove(module, "weight")` only when `prune.is_pruned(module)` is true. |
| `Task 4` gives a large difference when all filters stay | The input channels of the next layer were not selected | Select dimension 1 of each weight with the kept filters of the layer before it, and keep them in `keep_in`. |
| The fine-tuning takes more than 2 minutes | The laptop has few cores | Wait for it. The other sections are fast. |
| The latency of the `int8` file is higher than the `float32` file on the laptop | The `int8` kernels of LiteRT are tuned for Arm processors | Measure the files on the Raspberry Pi in section 10. |

## Credits

This lab adapts material from these sources:

- The book "Edge AI Engineering: Raspberry Pi" by Marcelo Rovai (chapter
  "Image Classification with ExecuTorch") and its repository
  EdgeML-with-Raspberry-Pi (github.com/Mjrovai/EdgeML-with-Raspberry-Pi,
  GPL-3.0, scripts `convert_mobv2_xnnpack_int8.py` and
  `gen_calibr_images.py`): the steps of PT2E quantization and the
  calibration with real images.
- The documentation of PyTorch (`torch.export`, `torch.nn.utils.prune`,
  BSD-3-Clause), of torchao (PT2E quantization, BSD-3-Clause), and of
  litert-torch (github.com/google-ai-edge/litert-torch, Apache-2.0): the
  function calls of the notebook.
- The chapter "Model Optimizations" of "Machine Learning Systems" by Vijay
  Janapa Reddi and contributors (mlsysbook.ai, CC BY-NC-SA 4.0): the
  methods of pruning and quantization.
- The dataset Fashion-MNIST by Zalando Research (MIT licence). The notebook
  downloads it. It is not in this repository.
