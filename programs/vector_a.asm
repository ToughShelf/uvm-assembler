; Пример 1. Вектор 0, 1, 2, 3, 4 в ячейках 600..604.
; «Не» каждого элемента записывается в ту же ячейку.
ldc 600
ldc 0
stm 0
ldc 600
ldc 1
stm 1
ldc 600
ldc 2
stm 2
ldc 600
ldc 3
stm 3
ldc 600
ldc 4
stm 4
ldm 600
not 600
ldm 601
not 601
ldm 602
not 602
ldm 603
not 603
ldm 604
not 604
