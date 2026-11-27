#!/bin/bash
# 3-serve.sh [PORT]: the OpenAI / Anthropic-compatible server (the fork's serve/) on 127.0.0.1:PORT (default 8080).
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$INK/polystrata"
exec "$PY" -m serve.server --engine strata --config "$INK/inkling-iq3s.json" --port "${1:-8080}" --host 127.0.0.1
