#!/bin/bash
# prof.sh NAME [env ...]: nsys profile of a 128-token decode of the fixed code prompt, top kernels by time.
N=$1; shift; S=${TMPDIR:-/tmp}
M=${MODEL:-${MODELS:-$HOME/inkling2-models}/Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf}; EXE=${EXE:-${INK:-$HOME/inkling2-p100}/build/strata-poly}
env "$@" CUDA_VISIBLE_DEVICES=0 ${CUDA_HOME:-/usr/local/cuda}/bin/nsys profile --cuda-graph-trace=node -t cuda -o $S/$N --force-overwrite true \
  $EXE --model $M --tokens $(cat $S/short.ids) --max-new 128 --max-context 32768 --kv q8_0 --threads 20 > /dev/null 2> $S/$N.err
grep generated $S/$N.err | cut -c1-120
${CUDA_HOME:-/usr/local/cuda}/bin/nsys stats -r cuda_gpu_kern_sum -f csv -o $S/$N $S/$N.nsys-rep > /dev/null 2>&1
${PY:-python3} -I - $S/${N}_cuda_gpu_kern_sum.csv ${TOP:-24} <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1]))); tot = sum(float(r['Total Time (ns)']) for r in rows)
print('total GPU ms %.0f, launches %d' % (tot / 1e6, sum(int(r['Instances']) for r in rows)))
for r in rows[:int(sys.argv[2])]:
    print('%5.1f%% %7.1f ms %6d %7.1f us  %s' % (100 * float(r['Total Time (ns)']) / tot, float(r['Total Time (ns)']) / 1e6,
          int(r['Instances']), float(r['Avg (ns)']) / 1e3, r['Name'][:120]))
PY
