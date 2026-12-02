# Этап 5. Поэлементное «не» вектора

Цель: побитовое «не» над вектором длины 5.
Результат записывается в исходный вектор.

Для каждой ячейки программа читает её через `ldm`
и сразу пишет инверсию через `not` по тому же адресу.
Инверсия — младшие 32 бита.

## Три примера

| Файл | Адреса | Исходный вектор |
|------|--------|-----------------|
| `programs/vector_a.asm` | 600..604 | 0, 1, 2, 3, 4 |
| `programs/vector_b.asm` | 700..704 | 10, 20, 30, 40, 50 |
| `programs/vector_c.asm` | 800..804 | 255, 300, 1024, 7, 65535 |

После выполнения в этих адресах лежат `~значение`,
а не исходные числа.

```bash
python3 -m src.assembler \
    --source programs/vector_a.asm \
    --output build/vector_a.bin \
    --test-mode off
python3 -m src.interpreter \
    --input build/vector_a.bin \
    --dump build/vector_a.json \
    --range 600-604
```

Так же запускаются `vector_b` (диапазон `700-704`)
и `vector_c` (диапазон `800-804`).

Проверка: `./os_scripts/test_stage5.sh` и
`python3 -m unittest tests.test_stage5`.
