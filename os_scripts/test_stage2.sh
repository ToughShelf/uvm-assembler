#!/bin/bash
# Этап 2: байты спецификации и размер двоичного файла.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p "$ROOT/build"

out="$(python3 -m src.assembler \
    --source "$ROOT/programs/spec_tests.asm" \
    --output "$ROOT/build/spec.bin" \
    --test-mode on)"

expected="$(printf '%s\n' \
    '0x2E, 0x96, 0x00, 0x00, 0x00' \
    '0xBC, 0xE4, 0x01, 0x00' \
    '0xCE, 0x50' \
    '0x8F, 0x8E, 0x01, 0x00' \
    'Размер двоичного файла: 15 байт')"

printf '%s\n' "$out"
if [[ "$out" != "$expected" ]]; then
    echo "Ошибка: байты не совпали со спецификацией"
    exit 1
fi

python3 - << 'PY'
from pathlib import Path

data = Path("build/spec.bin").read_bytes()
expected = bytes((
    0x2E, 0x96, 0x00, 0x00, 0x00,
    0xBC, 0xE4, 0x01, 0x00,
    0xCE, 0x50,
    0x8F, 0x8E, 0x01, 0x00,
))
if data != expected:
    raise SystemExit("файл не совпал со спецификацией")
print(f"Файл: {len(data)} байт")
PY
