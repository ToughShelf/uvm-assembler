#!/bin/bash
# Этап 1: поля A и B тестов из спецификации УВМ.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

out="$(python3 -m src.assembler \
    --source "$ROOT/programs/spec_tests.asm" \
    --output "$ROOT/build/spec.bin" \
    --test-mode on)"

expected="$(printf '%s\n' \
    'A=46, B=300' \
    'A=60, B=969' \
    'A=78, B=161' \
    'A=15, B=797')"

printf '%s\n' "$out"
if [[ "$out" != "$expected" ]]; then
    echo "Ошибка: поля не совпали со спецификацией"
    exit 1
fi
if [[ -e "$ROOT/build/spec.bin" ]]; then
    echo "Ошибка: двоичный файл на этапе 1 не записывается"
    exit 1
fi
echo "Поля совпали со спецификацией"
