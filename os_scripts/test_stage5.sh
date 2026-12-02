#!/bin/bash
# Этап 5: три вектора длины 5, «не» на месте.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p "$ROOT/build"

run_case() {
    local name="$1"
    local base="$2"
    local end="$3"
    python3 -m src.assembler \
        --source "$ROOT/programs/${name}.asm" \
        --output "$ROOT/build/${name}.bin" \
        --test-mode off
    python3 -m src.interpreter \
        --input "$ROOT/build/${name}.bin" \
        --dump "$ROOT/build/${name}.json" \
        --range "${base}-${end}"
}

run_case vector_a 600 604
run_case vector_b 700 704
run_case vector_c 800 804

python3 - << 'PY'
import json
from pathlib import Path

from src.machine import WORD_MASK

cases = (
    ("vector_a", 600, (0, 1, 2, 3, 4)),
    ("vector_b", 700, (10, 20, 30, 40, 50)),
    ("vector_c", 800, (255, 300, 1024, 7, 65535)),
)
for name, base, values in cases:
    cells = json.loads(Path(f"build/{name}.json").read_text())
    expect = [(~item) & WORD_MASK for item in values]
    if cells["memory"] != expect:
        raise SystemExit(f"{name}: дамп не совпал")
    shown = ", ".join(hex(item) for item in cells["memory"])
    print(f"{name} [{base}..{base + 4}]: {shown}")
PY
