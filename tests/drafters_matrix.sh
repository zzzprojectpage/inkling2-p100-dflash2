#!/bin/bash
# drafters_matrix.sh: llama.cpp (b12777 + local fixes), ISTA IQ3_S target, no drafter / ISTA DSpark / DFlash2 at 3 and 7 drafts.
T=${REPO:-$HOME/inkling2-p100-dflash2}/tests; M=${MODELS:-$HOME/inkling2-models}/llamacpp
rm -f ${REPO:-$HOME/inkling2-p100-dflash2}/results/drafters-2026-11-27/results.jsonl
export DFLASH2_SOFTCAP_AFTER=1
$T/llama_spec_run.sh none
for n in 3 7; do
  $T/llama_spec_run.sh dspark-n$n --spec-type draft-dspark -md $M/dspark-Inkling-2-Mini-Q8_0.gguf -ngld 99 --spec-draft-n-max $n
  $T/llama_spec_run.sh dflash2-n$n --spec-type draft-dflash2 -md $M/dflash2-Inkling-2-Mini-Q8_0-inkling.gguf -ngld 99 --spec-draft-n-max $n
done
echo MATRIX DONE
