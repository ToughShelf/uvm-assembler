#!/bin/bash
# Этап 4: побитовое «не» с результатом в памяти.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p "$ROOT/build"

python3 -m src.assembler \
    --source "$ROOT/programs/bit_not.asm" \
    --output "$ROOT/build/bit_not.bin" \
    --test-mode off

python3 -m src.interpreter \
    --input "$ROOT/build/bit_not.bin" \
    --dump "$ROOT/build/bit_not.json" \
    --range 500-511

python3 - << 'PY'
import json
from pathlib import Path

cells = json.loads(Path("build/bit_not.json").read_text())["memory"]
expect = {
    0: 0xFFFFFFFF,
    1: 0xFFFFFFFE,
    2: 0xFFFFFF00,
    11: 0xFFFFFED3,
}
for index, value in expect.items():
    if cells[index] != value:
        raise SystemExit(f"адрес {500 + index}: {cells[index]}")
print("~0 =", hex(cells[0]))
print("~1 =", hex(cells[1]))
print("~255 =", hex(cells[2]))
print("~300 =", hex(cells[11]))
PY
