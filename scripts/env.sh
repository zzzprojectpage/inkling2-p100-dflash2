# env.sh - settings every script reads.  Edit, then `source scripts/env.sh`.
export INK="${INK:-$HOME/inkling2-p100}"            # engine sources, builds, binaries, logs
export MODELS="${MODELS:-$HOME/inkling2-models}"    # model files (11.4 GB IQ3_S + 0.6 GB projector + 0.5 GB DFlash 2)
export CUDA_HOME="${CUDA_HOME:-/usr/local/cuda}"   # CUDA 12.x (CUDA 13 dropped sm_60: a P100 needs 12.x)
export CUDA_ARCH="${CUDA_ARCH:-60}"                 # 60 = Tesla P100; 61 GTX 10xx, 70 V100, 75 RTX 20xx, 86 RTX 30xx, 89 RTX 40xx
export JOBS="${JOBS:-$(nproc)}"
export REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export PY="${PY:-$INK/venv/bin/python}"
export PATH="$CUDA_HOME/bin:$INK/venv/bin:$PATH"
export POLY_COMMIT=fb9880ff
export LLAMA_PIN=3cf03257f219afbe7334045ff7c6a06ac68c627d   # the llama.cpp the fork builds its ggml / prompt kernels from
export LLAMA_NEW=b12777                                      # llama.cpp for the picture encoder and the DFlash 2 converter
