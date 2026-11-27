#!/bin/bash
# 2-models.sh - ISTA-DASLab's IQ3_S and picture projector, the DFlash 2 drafter (this repo's release, or rebuilt with
# 2b-make-dflash2.sh), the tokenizer pack and the server config.
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p "$MODELS"
"$INK"/venv/bin/pip install -q -U "huggingface_hub[cli]"
"$INK"/venv/bin/hf download ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf mmproj-Inkling-2-Mini-BF16.gguf --local-dir "$MODELS"
D2="$MODELS/inkling2-dflash2-Q8_0.gguf"
if [ ! -f "$D2" ]; then
  curl -fL -o "$D2.part" "${DFLASH2_URL:-https://github.com/zzzprojectpage/inkling2-p100-dflash2/releases/download/v1.0/inkling2-dflash2-Q8_0.gguf}" && mv "$D2.part" "$D2"
fi
( cd "$MODELS" && sha256sum -c "$REPO/SHA256SUMS" --ignore-missing )
# the tokenizer pack the server reads
STRATA_GGUF_PY="$INK/llama.cpp-df2/gguf-py" "$PY" -I "$INK/polystrata/tools/strata_tokenizer.py" --gguf "$MODELS/Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf" --out "$INK/pack"
# the server config
sed -e "s#@INK@#$INK#g; s#@MODELS@#$MODELS#g; s#@CUDA@#$CUDA_HOME#g" "$REPO/configs/inkling-iq3s.json.in" > "$INK/inkling-iq3s.json"
if [ "$CUDA_ARCH" -ge 75 ]; then   # the *_SM60 / Pascal switches are for GP100; keep the DFlash 2 ones
  "$PY" - "$INK/inkling-iq3s.json" <<'PY'
import json, sys
p = sys.argv[1]; c = json.load(open(p))
c["env"] = {k: v for k, v in c["env"].items() if k.startswith("STRATA_INK_DF2") or k == "STRATA_INK_FAST_CTRL"}
json.dump(c, open(p, "w"), indent=1)
PY
fi
echo "config: $INK/inkling-iq3s.json"
