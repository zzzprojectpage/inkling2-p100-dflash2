# Inkling-2-Mini IQ3_S (ISTA-DASLab) on a Tesla P100, with a DFlash 2 drafter

Thinking Machines Lab's **Inkling-2-Mini** (26B looped MoE, 128 experts), in **ISTA-DASLab's GSQ-RCO IQ3_S** quant
([ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF), 11.4 GB,
99.2% of the base model on their AIME25 / GPQA-Diamond / LiveCodeBench average), served on **one Tesla P100 16 GB** at
**58-74 tok/s**, with pictures, a 128K context (tested up to 228K) and the **DFlash 2** drafter
([incoai/Inkling-2-Mini-DFlash2](https://huggingface.co/incoai/Inkling-2-Mini-DFlash2)) ported into the engine.

The engine is the [PolyStrata-Inkling2](https://github.com/KurrynDev13/PolyStrata-Inkling2) fork of
[Strata](https://github.com/Niko1221/Strata) (commit `fb9880ff`) with the patches in `patches/`. Everything here was
measured on one PC: Tesla P100-PCIE-16GB (CUDA 12.9, sm_60), Xeon E5-2697 v3 (14 cores), 128 GB RAM, Ubuntu 24.04.
Nothing was tested on other cards (see "Other GPUs").

## Results

| | before (the fork as downloaded) | **this setup** |
|---|---:|---:|
| Decode, 38-token code prompt, 256 tokens, greedy (engine alone) | 28.5 tok/s | **73.8 tok/s** (50.4 without a drafter) |
| Through the server, short answer: greedy / sampled (temperature 1.0) | - | **70.5 / 58.5 tok/s** |
| Reasoning at effort high, sampled (engine alone) | - | **65 tok/s** |
| Prompt reading, 5.6K / 11.4K / 46K tokens | 289 tok/s (5.6K) | **361 / 347 / 291 tok/s** |
| Decode after a 5.6K / 46K prompt | 29 tok/s (5.6K) | **48-50 / 36-37 tok/s** |
| 227,771-token prompt (needle test) | - | read at 155 tok/s, needle found, answers at 13 tok/s |
| Five hard tasks (`tests/tasks.py`), effort none / high | - | **5/5 at 59 tok/s / 5/5 at 58 tok/s** |
| Experts in VRAM | 2,688 of 3,072 | **all 3,072** |

DFlash 2 against the DSpark drafter the model ships with, same engine and requests, window 4:

| | DSpark | **DFlash 2** |
|---|---:|---:|
| code greedy | 68.8 tok/s | **73.8** (+7%) |
| code sampled (2 seeds) | 65.1 / 61.0 | **71.4 / 70.7** |
| prose sampled | 43.6 / 43.4 | **51.1 / 49.1** (+13-17%) |
| reasoning, effort high | 59.2 / 58.2 | **65.3 / 64.6** (+10%) |
| after a 5.6K-token document | 50.9 / 47.9 | 50.3 / 47.8 (same) |

Kernel quality check: teacher-forced top-40 comparison against the fork's stock kernels on the same file (two texts,
448 positions): same top-1 token 95.8-98.0%, mean KL 0.004-0.006. That is float summation order only (a single
reordered kernel gives the same); with the drafter, greedy output is token for token the output without it.

All numbers, logs and the method: `REPORT.md` and `results/`.

## Step by step

You need: Linux, an NVIDIA card with its driver, **CUDA 12.x** (CUDA 13 cannot build for a P100), gcc/g++, cmake,
ninja (or let the venv bring them), git, curl, python3 3.11+, about 25 GB of disk, 16 GB of VRAM, ~8 GB of free RAM.

```bash
git clone https://github.com/zzzprojectpage/inkling2-p100-dflash2.git && cd inkling2-p100-dflash2
nano scripts/env.sh          # INK (engine folder), MODELS (model folder), CUDA_HOME, CUDA_ARCH (60 = P100)
scripts/1-build.sh           # the fork + patches, llama.cpp pins, the engine and the picture encoder (~20-40 min)
scripts/2-models.sh          # ISTA IQ3_S + projector (12 GB), the DFlash 2 file (this repo's release), tokenizer pack, server config
scripts/3-serve.sh 8080      # OpenAI API at http://127.0.0.1:8080/v1, Anthropic at /v1/messages, chat page at /
```

The DFlash 2 file is the [v1.0 release](https://github.com/zzzprojectpage/inkling2-p100-dflash2/releases/tag/v1.0) asset (https://github.com/zzzprojectpage/inkling2-p100-dflash2/releases/download/v1.0/inkling2-dflash2-Q8_0.gguf). Instead of downloading it, `scripts/2b-make-dflash2.sh` rebuilds it from incoai's checkpoint (needs
~3 GB of downloads including CPU PyTorch); `2-models.sh` then finds it. `SHA256SUMS` has the files' hashes.

Try it:

```bash
python3 tools/chat.py 8080 "Write a Python LRU cache class." --max 400 --effort none
python3 tools/chat.py 8080 "What is in this picture?" --image some.png --effort none
```

Model name `inkling`. `reasoning_effort` takes Inkling's own levels: none 0, minimal 0.1, low 0.2, medium 0.7,
high 0.9, xhigh 0.99, max 0.99 (its template's scale; xhigh and max are the same; Inkling still thinks a little at
"none"). The fork's server folded them Qwen-style (high and max -> 0.99, minimal -> off); `patches/polystrata/0007`
passes them through. Temperature 1.0 and top-p 1.0 are the model card's defaults and the config's.

The config serves 131,072 tokens of context (`--max-context`); 262144 works too (a 227,771-token prompt was tested),
but past ~150K the attention cache starts pushing experts out of VRAM on a 16 GB card and decoding slows down.

### Next to other models (llama-swap)

`configs/inkling-launch` starts the server for llama-swap; an entry:

```yaml
  inkling:
    name: "Inkling-2-Mini IQ3_S (ISTA-DASLab GSQ-RCO)"
    cmd: /path/to/inkling-launch /path/to/inkling-iq3s.json ${PORT}
    metadata:
      reasoning: [off, minimal, low, medium, high, xhigh, max]   # e.g. for a script that turns this into OpenCode variants
    ttl: 0
```

(edit the two paths inside `inkling-launch` first). It uses ~4 GB of RAM and all of a 16 GB card.

### Other GPUs

`CUDA_ARCH` in `scripts/env.sh` sets the card. The `*_SM60` / XMAD kernels are written for Pascal GP100; on a card of
compute capability 7.5 or newer `2-models.sh` leaves those switches out and keeps the DFlash 2 ones. The DFlash 2 port
itself is plain CUDA, but **it was only tested on the P100**. A smaller card needs a smaller `--max-context` (the
attention cache is ~17 KB a token with `--kv q8_0`; the engine moves experts to the CPU when VRAM runs out).

## How the ISTA quant was made to run here

The ISTA files need llama.cpp b12611 or newer, and the Strata release had no engine for Inkling's looped
architecture. PolyStrata-Inkling2 runs it (`inkling2_loop`: 24 layers, 12 of them looped 3 times = 48 layer visits a
token) and reads GGUF directly, so it took four fixes (`patches/polystrata/0001`):

1. **Building for sm_60**: an ambiguous `max(long long, long)` and `__dp4a` calls without the Pascal fallback (sm_60
   has no dp4a) in `kernels_inkling2.cu`.
2. **IQ1_S had no GPU kernel.** The GSQ-RCO search put layers 0-2's gate/up experts in IQ1_S, so 384 experts ran on the
   CPU and the GPU waited 24.7 ms a token for them. Added llama.cpp's IQ1_S dot product and dequantizer to the fork's
   expert and dense paths: same answer, token for token.
3. **All experts in VRAM.** The attention cache's growth always cut experts out of the cache, even with 5 GB of the
   card free; now it takes the free VRAM first: 2,926 -> 3,072 experts in VRAM.
4. The picture encoder built against llama.cpp b12777 (the fork's pinned llama.cpp predates Inkling's projector).

## How it was made fast on the P100

Measured on the 38-token code prompt, 256 greedy tokens (engine alone), each step on top of the one before, by
profiling with Nsight Systems and fixing the largest item:

| step | tok/s |
|---|---:|
| fork as downloaded (IQ1_S experts on the CPU) | 28.5 |
| IQ1_S on the GPU, all experts in VRAM | 30.8 |
| dense K-quant matrices on Pascal XMAD kernels (`STRATA_KQ_DENSE_SM60`, from the author's Qwen P100 work) | 32.0 |
| loop controllers: 8 lanes an output, float4 loads, one-pass down (`STRATA_INK_CTRL_SM60`, `STRATA_INK_FAST_CTRL`): 90 -> 30 us a layer visit | 35.3 |
| routed experts on a new staged kernel (`STRATA_SLOTS_SM60`, `slots_sm60.cuh`): codebooks and sign masks in shared memory, activations as 16-bit pairs, XMAD multiply-adds; IQ1_S/IQ2/IQ3 gate-up and IQ4_NL down. The stock kernels ran at ~95 GB/s, compute-bound on emulated byte ops | 43.4 |
| decode attention spread over the card (`STRATA_INK_SPLIT_KEYS=32`): under 128 keys it ran as 8 blocks on a 56-SM card | 46.2 |
| BF16 products a warp a row instead of a 1,024-thread block (`STRATA_P100_GEMV`), lane tuning | 50.4 |
| DSpark drafter (the model's own), window 4 | 67.9 |
| **DFlash 2 drafter**, window 4 | **73.8** |

Also: sm_60 dp4a as PRMT + XMAD instead of the byte-wise form in llama.cpp's prompt kernels (same integers; prompt
reading 293 -> 336 tok/s), `--prompt-batch 2048` (-> 366 tok/s), a vectorized q8_0 KV attention read
(`STRATA_INK_ATTN_Q8V`, +1-3%). Tried and not kept (no gain): L1-cached global loads for the IQ kernels, 4-bit drafter
matrices, other lane / split / window settings (`REPORT.md`).

### DFlash 2

The fork had no DFlash 2. It was first made to work in llama.cpp b12777 (`patches/llama.cpp/0002`), which drafts
3 of ~20,000 tokens right until four fixes: the tap ids as in the checkpoint (5, 23, 41, 48: layer visits ending at the
final norm, not Qwen's +1), the real 200,058-token vocabulary instead of the padded 201,024 (`tools/fix_dflash2_vocab.py`),
Inkling's embedding norm on the drafter's input embeddings, and the selector's soft cap after the path correction
(the checkpoint's `selector_softcap_mode`). On llama.cpp it then beat DSpark by 7-12% at 3 drafts, 22-31% at 7, but
llama.cpp runs the target at 25 tok/s on this card, half of the patched fork.

So it was ported into the fork (`patches/polystrata/0006`): the same taps, drafter K/V rings, prompt-cache state and
draft window as DSpark; its own context update (taps -> fc -> hidden_norm -> each layer's K/V), block pass (5 layers
with the 2-tap dynamic convolution before and after attention and the FFN; attention over the 2,048-key ring plus the
block), and head (the model's head on the drafted rows, a top-16, the selector lattice, a greedy walk). A draft round
took 7.7 ms as first written; then 6.2 ms (the 8 rows as two 4-column launches of the Pascal dense kernel,
`STRATA_INK_DF2_SPLIT=4`), 5.7 ms (top-16 staged in shared memory: 478 -> ~30 us), 5.1 ms (grouped-query attention).
The full 8-row block as trained (`STRATA_INK_DF2_FULL=1`) with 3 drafts checked (`--window 4`) was best.

## What is in this repository

- `patches/polystrata/` - the seven engine patches (`git am` on PolyStrata-Inkling2 `fb9880ff`).
- `patches/llama.cpp/` - 0001 sm_60 dp4a for the pinned llama.cpp `3cf03257`; 0002 DFlash 2 for Inkling and 0003 the
  same dp4a change for llama.cpp `b12777`.
- `scripts/` - build, models, DFlash 2 rebuild, serve.
- `configs/` - the server config template and the llama-swap launcher.
- `tools/` - `fix_dflash2_vocab.py`; `chat.py` (one request); `tok.py`; `cli.sh` (engine alone); `forced.sh` +
  `topk_compare.py` (the teacher-forced quality check); `prof.sh` (Nsight profile); `drafter_cli_bench.sh`.
- `tests/` - `tasks.py` (five tasks with brute-force-checked answers), `cmp_client.py` (the server suite),
  `spec_bench.py`, `llama_spec_run.sh`, `drafters_matrix.sh` (the llama.cpp drafter comparison), `long_ctx.py` (needle).
- `results/` - the raw results; `REPORT.md` - the full log of what was done and measured.

## Licences and credit

Engine patches: MIT, as the fork (`LICENSE-polystrata-MIT`). llama.cpp patches: MIT, as llama.cpp. The DFlash 2 GGUF in
the release is a modified copy of incoai's Apache-2.0 weights (see `NOTICE-dflash2.md`). Inkling-2-Mini: Thinking
Machines Lab (Apache-2.0, plus its acceptable use policy); the IQ3_S quant: ISTA-DASLab (GSQ, RCO); the engine:
Strata and PolyStrata; DFlash 2: Inco AI and z-lab.
