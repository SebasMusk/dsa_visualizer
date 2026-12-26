"""---
titulo: Ventana que se desliza: el mínimo
problema: https://cses.fi/problemset/task/3221
original: Sliding Window Minimum
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  cola: rejilla  # 2d crece deque dos_indices mengua parejas
entrada: |
  8 3
  5 3 4 17
salida: |
  2
---"""
# Si entra un número más pequeño, los mayores que él que ya estaban no volverán a ser el mínimo mientras
# dure: se quitan. Queda una cola que sube, con el mínimo delante.
from collections import deque

n, k = map(int, input().split())
x, a, b, c = map(int, input().split())
cola = deque()                              # (valor, posición)
res = 0
for i in range(n):
    while cola and cola[-1][0] >= x:
        cola.pop()
    cola.append((x, i))
    if cola[0][1] <= i - k:                 # se ha quedado fuera de la ventana
        cola.popleft()
    if i >= k - 1:
        res ^= cola[0][0]
    x = (a * x + b) % c
print(res)
