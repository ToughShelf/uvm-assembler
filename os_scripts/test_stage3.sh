#!/bin/bash
# Этап 3: копия массива и JSON-дамп памяти.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p "$ROOT/build"

python3 -m src.assembler \
    --source "$ROOT/programs/copy_array.asm" \
    --output "$ROOT/build/copy.bin" \
    --test-mode off

python3 -m src.interpreter \
    --input "$ROOT/build/copy.bin" \
    --dump "$ROOT/build/copy.json" \
    --range 300-404

python3 - << 'PY'
import json
from pathlib import Path

payload = json.loads(Path("build/copy.json").read_text())
values = [11, 22, 33, 44, 55]
cells = payload["memory"]
if cells[0:5] != values or cells[100:105] != values:
    raise SystemExit("копия массива не совпала")
print("Источник:", cells[0:5])
print("Копия:", cells[100:105])
PY
