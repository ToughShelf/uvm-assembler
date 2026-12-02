# Этап 4. Побитовое «не»

Цель: выполнить команду АЛУ. Операнд снимается
со стека, результат записывается в память.

Инверсия считается в 32 битах:
`(~значение) & 0xFFFFFFFF`.

## Команда

`not N` (A = 15) пишет инверсию вершины стека
в ячейку с адресом N. Адрес — поле B, биты 7–30.

```text
ldc 0
not 500
```

В ячейке 500 оказывается `0xFFFFFFFF`.

## Тест

`programs/bit_not.asm` считает «не» для 0, 1, 255
и для числа 300, прочитанного из памяти.

| Адрес | Значение      |
|-------|---------------|
| 500   | `~0`          |
| 501   | `~1`          |
| 502   | `~255`        |
| 511   | `~300`        |

```bash
python3 -m src.assembler \
    --source programs/bit_not.asm \
    --output build/bit_not.bin \
    --test-mode off
python3 -m src.interpreter \
    --input build/bit_not.bin \
    --dump build/bit_not.json \
    --range 500-511
```

Проверка: `./os_scripts/test_stage4.sh` и
`python3 -m unittest tests.test_stage4`.
