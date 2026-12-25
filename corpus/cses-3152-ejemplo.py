"""---
titulo: La lista después de k pasadas de la burbuja
problema: https://cses.fi/problemset/task/3152
original: Bubble Sort Rounds II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  mano: monticulo  # 1d heapq list
  res: lista  # 1d crece list
entrada: |
  7 2
  5 8 3 9 1 4 2
salida: |
  3 5 1 4 2 8 9
---"""
# En una pasada, la burbuja lleva un número en la mano: con cada uno que se encuentra, suelta el menor de los dos. Dar k pasadas es llevar k en la mano, y soltar siempre el menor.
from heapq import heappush, heappop

n, k = map(int, input().split())
x = list(map(int, input().split()))
mano = []
res = []
for v in x:
    heappush(mano, v)
    if len(mano) > k:
        res.append(heappop(mano))
while mano:
    res.append(heappop(mano))
print(*res)
