#!/bin/bash
# cli.sh IDS MAXNEW [engine args...]: the served engine switches, one CLI run; prints the speed line.
IDS=$1; N=$2; shift 2
E="STRATA_KQ_DENSE_SM60=1 STRATA_INK_FAST_CTRL=1 STRATA_INK_CTRL_SM60=1 STRATA_SLOTS_SM60=1 STRATA_INK_SPLIT_KEYS=32 STRATA_P100_GEMV=1 STRATA_SLOTS_PASSES=1 STRATA_KQ_TPR_SMALL=8 STRATA_INK_ATTN_Q8V=1"
env $E $CLI_ENV CUDA_VISIBLE_DEVICES=0 ${EXE:-${INK:-$HOME/inkling2-p100}/build/strata-poly} --model ${MODELS:-$HOME/inkling2-models}/Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf \
  --tokens @$IDS --max-new $N --max-context 32768 --kv q8_0 --threads 20 "$@" 2> ${ERR:-/dev/stderr} > ${OUT:-/dev/null}
