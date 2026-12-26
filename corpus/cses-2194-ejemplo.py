"""---
titulo: Los dos puntos más cercanos
problema: https://cses.fi/problemset/task/2194
original: Minimum Euclidean Distance
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  p: puntos  # 2d dos_indices fija geometria parejas tuple_list
  cerca: lista  # 2d dos_indices en_orden geometria mengua parejas tuple_list
entrada: |
  8
  1 1
  9 3
  4 7
  6 2
  12 6
  3 4
  10 8
  7 5
salida: |
  8
---"""
# De izquierda a derecha, con los puntos que aún pueden mejorar en una lista ordenada por su y:
# solo hay que mirar los que están a menos de d en vertical, que son muy pocos.
from bisect import bisect_left, insort
from math import isqrt

n = int(input())
p = sorted(tuple(map(int, input().split())) for _ in range(n))
cerca = []                                  # (y, x)
mejor = 8 * 10**18                          # la distancia, al cuadrado
atras = 0
for x, y in p:
    d = isqrt(mejor) + 1
    while p[atras][0] < x - d:
        a, b = p[atras]
        cerca.pop(bisect_left(cerca, (b, a)))
        atras += 1
    i = bisect_left(cerca, (y - d, 0))
    while i < len(cerca) and cerca[i][0] <= y + d:
        b, a = cerca[i]
        mejor = min(mejor, (x - a)**2 + (y - b)**2)
        i += 1
    insort(cerca, (y, x))
print(mejor)
