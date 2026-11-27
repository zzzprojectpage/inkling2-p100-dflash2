#!/bin/bash
# llama_spec_run.sh LABEL [llama-server draft args...]: start llama.cpp's server on 10199 with the IQ3_S target, run spec_bench.py, stop it.
L=$1; shift
B=$HOME/Inkling2-P100; OUT=$B/results/drafters-2026-11-27; mkdir -p $OUT
CUDA_VISIBLE_DEVICES=0 $B/src/llama.cpp-df2/build-sm60/bin/llama-server -m ${MODELS:-$HOME/inkling2-models}/Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf \
  -ngl 99 -c ${CTX:-16384} -ub ${UB:-512} -t 20 ${FIT:---fit off} --jinja --parallel 1 --host 127.0.0.1 --port 10199 --no-webui "$@" > $OUT/server-$L.log 2>&1 &
P=$!
for i in $(seq 300); do curl -sf -m 2 http://127.0.0.1:10199/health > /dev/null && break; kill -0 $P 2>/dev/null || { echo "server died"; tail -20 $OUT/server-$L.log; exit 1; }; sleep 1; done
echo "[$L] ready after ${i}s, VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader -i 0)"
${PY:-python3} -I $B/tests/spec_bench.py 10199 $L $OUT/results.jsonl --reps ${REPS:-2} ${ONLY:+--only $ONLY}
kill $P; wait $P 2>/dev/null
