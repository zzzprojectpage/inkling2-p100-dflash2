#!/bin/bash
# 1-build.sh - the engine (PolyStrata-Inkling2 fb9880ff + the P100 / DFlash 2 patches), the picture encoder, the Python
# environment of the server.  Needs: git, cmake, ninja (or the venv's), gcc/g++, CUDA 12.x, python3 (3.11+), curl.
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p "$INK"/{bin,logs,pack}
cd "$INK"
# Python for the server and the tools
[ -x venv/bin/python ] || python3 -m venv venv
venv/bin/pip install -q --upgrade pip
# 1. the fork at the tested commit, with the patches
if [ ! -d polystrata ]; then
  git clone https://github.com/KurrynDev13/PolyStrata-Inkling2.git polystrata
  git -C polystrata checkout -q -b p100 "$POLY_COMMIT"
  git -C polystrata -c user.name=p100 -c user.email=p100@localhost am -q "$REPO"/patches/polystrata/*.patch
fi
venv/bin/pip install -q -r polystrata/requirements.txt
# 2. the pinned llama.cpp the engine takes ggml and the prompt kernels from, with the sm_60 dp4a patch
if [ ! -d llama.cpp ]; then
  mkdir llama.cpp && curl -sfL "https://codeload.github.com/ggml-org/llama.cpp/tar.gz/$LLAMA_PIN" | tar xz -C llama.cpp --strip-components=1
  patch -d llama.cpp -p1 < "$REPO"/patches/llama.cpp/0001-sm60-xmad-dp4a-pinned-3cf03257.patch
fi
# 3. the engine
SM60=OFF; [ "$CUDA_ARCH" -lt 75 ] && SM60=ON
cmake -S polystrata -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_EXPERIMENTAL_SM60=$SM60 \
  -DCMAKE_CUDA_ARCHITECTURES="$CUDA_ARCH" -DCMAKE_CUDA_COMPILER="$CUDA_HOME/bin/nvcc" -DSTRATA_GGML_DIR="$INK/llama.cpp" \
  -DSTRATA_BUILD_TESTS=OFF -DGGML_NATIVE=ON
ninja -C build -j "$JOBS" strata-poly
cp -p build/strata-poly bin/
# 4. llama.cpp b12777 (Inkling's picture projector; the DFlash 2 converter), with the DFlash 2 fixes
if [ ! -d llama.cpp-df2 ]; then
  mkdir llama.cpp-df2 && curl -sfL "https://codeload.github.com/ggml-org/llama.cpp/tar.gz/$LLAMA_NEW" | tar xz -C llama.cpp-df2 --strip-components=1
  patch -d llama.cpp-df2 -p1 < "$REPO"/patches/llama.cpp/0002-dflash2-for-inkling-b12777.patch
  patch -d llama.cpp-df2 -p1 < "$REPO"/patches/llama.cpp/0003-sm60-xmad-dp4a-b12777.patch
fi
cmake -S polystrata/tools/vision -B build-vision -G Ninja -DCMAKE_BUILD_TYPE=Release -DLLAMA_DIR="$INK/llama.cpp-df2" -DSTRATA_PORTABLE=OFF
ninja -C build-vision -j "$JOBS" strata-vision
cp -p build-vision/bin/strata-vision bin/
echo "built: $INK/bin/strata-poly and $INK/bin/strata-vision"
