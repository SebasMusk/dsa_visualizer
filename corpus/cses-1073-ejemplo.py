"""---
titulo: Torres de cubos
problema: https://cses.fi/problemset/task/1073
original: Towers
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  cimas: lista  # 1d crece list
entrada: |
  8
  3 8 2 1 5 4 6 2
salida: |
  3
---"""
# Cada cubo va sobre el más pequeño que sea mayor que él: así se gasta la torre que menos sirve.
from bisect import bisect_right

n = int(input())
cimas = []                                  # el cubo de arriba de cada torre, de menor a mayor
for cubo in map(int, input().split()):
    i = bisect_right(cimas, cubo)
    if i == len(cimas):
        cimas.append(cubo)
    else:
        cimas[i] = cubo
print(len(cimas))
