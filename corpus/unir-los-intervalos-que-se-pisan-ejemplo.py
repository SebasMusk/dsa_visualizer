"""---
titulo: Unir los intervalos que se pisan
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  intervalos: intervalos  # 2d fija intervalos parejas tuple_list
  unidos: intervalos  # 2d crece dos_indices intervalos list parejas
entrada: |
  6
  8 10
  1 3
  2 6
  15 18
  9 12
  17 20
salida: |
  1 6
  8 12
  15 20
---"""
# Ordenados por dónde empiezan, cada uno o empieza dentro del último, y lo alarga, o ya queda aparte.
n = int(input())
intervalos = sorted(tuple(map(int, input().split())) for _ in range(n))
unidos = []
for l, r in intervalos:
    if unidos and l <= unidos[-1][1]:
        unidos[-1][1] = max(unidos[-1][1], r)
    else:
        unidos.append([l, r])
for l, r in unidos:
    print(l, r)
