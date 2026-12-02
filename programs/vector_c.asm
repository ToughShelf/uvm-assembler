; Пример 3. Вектор 255, 300, 1024, 7, 65535 в 800..804.
; «Не» каждого элемента записывается в ту же ячейку.
ldc 800
ldc 255
stm 0
ldc 800
ldc 300
stm 1
ldc 800
ldc 1024
stm 2
ldc 800
ldc 7
stm 3
ldc 800
ldc 65535
stm 4
ldm 800
not 800
ldm 801
not 801
ldm 802
not 802
ldm 803
not 803
ldm 804
not 804
