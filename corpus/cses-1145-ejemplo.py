"""---
titulo: Subsecuencia creciente más larga
problema: https://cses.fi/problemset/task/1145
original: Increasing Subsequence
tema: dp
nivel: 3
autor: ejemplo
vistas:
  fin: lista  # 1d crece list
entrada: |
  8
  7 3 5 3 6 2 9 8
salida: |
  4
---"""
# fin[k]: con qué número puede acabar, como poco, una subsecuencia de k + 1. Siempre está en orden.
from bisect import bisect_left

n = int(input())
fin = []
for x in map(int, input().split()):
    k = bisect_left(fin, x)
    if k == len(fin):
        fin.append(x)
    else:
        fin[k] = x
print(len(fin))
