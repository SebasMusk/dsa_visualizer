"""---
titulo: Proyectos que no se pisan
problema: https://cses.fi/problemset/task/1140
original: Projects
tema: dp
nivel: 3
autor: ejemplo
vistas:
  p: lista  # 2d crece ordena tuple_list
  mejor: lista  # 1d crece list
entrada: |
  5
  2 4 4
  3 6 6
  6 8 2
  5 7 3
  9 9 4
salida: |
  11
---"""
# Ordenados por su final: con cada uno, o se deja, o se suma lo mejor de los que acaban antes de que
# empiece.
from bisect import bisect_left

n = int(input())
p = []
for _ in range(n):
    inicio, fin, premio = map(int, input().split())
    p.append((fin, inicio, premio))
p.sort()
mejor = [0]                                 # con los i primeros
for fin, inicio, premio in p:
    antes = bisect_left(p, (inicio,))
    mejor.append(max(mejor[-1], mejor[antes] + premio))
print(mejor[n])
