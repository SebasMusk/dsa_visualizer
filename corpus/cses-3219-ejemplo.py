"""---
titulo: Ventana que se desliza: el menor que falta
problema: https://cses.fi/problemset/task/3219
original: Sliding Window Mex
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d fija list
  veces: lista  # 1d cuenta list
  faltan: monticulo  # 1d heapq identidad list
entrada: |
  7 4
  2 0 1 0 3 1 9
salida: |
  3 2 2 2
---"""
# El que falta nunca pasa de k, así que basta con los números de 0 a n. En un montículo están los que puede que falten: si el de arriba está en la ventana se tira, y ya volverá a
# entrar cuando salga de ella.
from heapq import heappush, heappop

n, k = map(int, input().split())
v = list(map(int, input().split()))
veces = [0] * (n + 1)
faltan = list(range(n + 1))                 # en orden ya es un montículo
for i in range(n):
    if v[i] <= n:
        veces[v[i]] += 1
    if i >= k and v[i - k] <= n:
        sale = v[i - k]
        veces[sale] -= 1
        if veces[sale] == 0:
            heappush(faltan, sale)
    if i >= k - 1:
        while veces[faltan[0]] > 0:
            heappop(faltan)
        print(faltan[0], end=" ")
print()
