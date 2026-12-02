; Источник: адреса 300..304, значения 11 22 33 44 55.
; stm снимает значение, затем адрес: память[адрес + смещение].
ldc 300
ldc 11
stm 0
ldc 300
ldc 22
stm 1
ldc 300
ldc 33
stm 2
ldc 300
ldc 44
stm 3
ldc 300
ldc 55
stm 4

; Копия тех же пяти ячеек на адреса 400..404.
ldc 400
ldm 300
stm 0
ldc 400
ldm 301
stm 1
ldc 400
ldm 302
stm 2
ldc 400
ldm 303
stm 3
ldc 400
ldm 304
stm 4
