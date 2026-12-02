; Пример 2. Вектор 10, 20, 30, 40, 50 в ячейках 700..704.
; «Не» каждого элемента записывается в ту же ячейку.
ldc 700
ldc 10
stm 0
ldc 700
ldc 20
stm 1
ldc 700
ldc 30
stm 2
ldc 700
ldc 40
stm 3
ldc 700
ldc 50
stm 4
ldm 700
not 700
ldm 701
not 701
ldm 702
not 702
ldm 703
not 703
ldm 704
not 704
