#!/bin/bash
# drafter_cli_bench.sh LABEL [engine args...]: code greedy 256, code / prose sampled 256 (2 seeds), reasoning sampled
# at effort high 1500 (2 seeds) on the engine alone; one line a run to results/drafters-2026-11-27/cli.txt
L=$1; shift; T=${REPO:-$HOME/inkling2-p100-dflash2}/tools; O=${REPO:-$HOME/inkling2-p100-dflash2}/results/drafters-2026-11-27; mkdir -p $O
S=${TMPDIR:-/tmp}
run() { local name=$1; shift; ERR=$S/b.err $T/cli.sh "$@"; echo "$L $name $(grep generated $S/b.err | sed 's/.*generated //; s/ (.*left out, / | /')" | tee -a $O/cli.txt; }
run code-greedy $T/short.ids 256 "$@"
for seed in 1 2; do
  run code-s$seed $T/short.ids 256 --temperature 1.0 --top-p 1.0 --seed $seed "$@"
  run prose-s$seed $T/prose.ids 256 --temperature 1.0 --top-p 1.0 --seed $seed "$@"
  run reason-s$seed $T/reason.ids 1500 --temperature 1.0 --top-p 1.0 --seed $seed "$@"
done
