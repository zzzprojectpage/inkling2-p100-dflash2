#!/bin/bash
# 2b-make-dflash2.sh - rebuild inkling2-dflash2-Q8_0.gguf from incoai's checkpoint instead of downloading it:
# llama.cpp b12777's converter (patched: tap ids as in the checkpoint), then tools/fix_dflash2_vocab.py (the real
# 200,058-token vocabulary and Inkling's embedding norm, taken from ISTA-DASLab's DSpark GGUF).  Needs ~3 GB of
# downloads (incl. CPU PyTorch for the converter).
set -euo pipefail
source "$(dirname "$0")/env.sh"
W="$MODELS/dflash2-build"; mkdir -p "$W"
[ -x "$INK/venv-convert/bin/python" ] || python3 -m venv "$INK/venv-convert"
VC="$INK/venv-convert/bin"
"$VC"/pip install -q torch --index-url https://download.pytorch.org/whl/cpu
"$VC"/pip install -q numpy sentencepiece transformers safetensors protobuf jinja2 "huggingface_hub[cli]"
"$VC"/pip install -q -e "$INK/llama.cpp-df2/gguf-py"
"$VC"/hf download incoai/Inkling-2-Mini-DFlash2 model.safetensors config.json --local-dir "$W/src"
"$VC"/hf download thinkingmachines/Inkling-2-Mini config.json tokenizer.json tokenizer_config.json special_tokens_map.json chat_template.jinja --local-dir "$W/target"
"$VC"/hf download ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF dspark-Inkling-2-Mini-Q8_0.gguf --local-dir "$W"
# the draft config has eos/pad null, which the converter cannot write: Inkling's ids
"$VC"/python - "$W/src/config.json" <<'PY'
import json, sys
p = sys.argv[1]; c = json.load(open(p))
c.pop("bos_token_id", None); c["eos_token_id"] = 200006; c["pad_token_id"] = 199999
json.dump(c, open(p, "w"), indent=1)
PY
DFLASH_TAP_AS_IS=1 "$VC"/python "$INK/llama.cpp-df2/convert_hf_to_gguf.py" "$W/src" --target-model-dir "$W/target" --outtype q8_0 --outfile "$W/dflash2-raw.gguf"
INK="$INK" "$VC"/python -I "$REPO/tools/fix_dflash2_vocab.py" "$W/dflash2-raw.gguf" "$W/dspark-Inkling-2-Mini-Q8_0.gguf" "$MODELS/inkling2-dflash2-Q8_0.gguf"
echo "made $MODELS/inkling2-dflash2-Q8_0.gguf (the build folder $W can be deleted)"
