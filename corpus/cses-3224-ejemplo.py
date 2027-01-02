"""---
titulo: Ventana que se desliza: el que más sale
problema: https://cses.fi/problemset/task/3224
original: Sliding Window Mode
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d fija list
  veces: mapa  # map mapa
  orden: monticulo  # 2d dos_indices heapq parejas tuple_list
entrada: |
  7 4
  3 1 3 2 1 1 2
salida: |
  3 1 1 1
---"""
# En un montículo, las parejas (cuántas veces, número): la moda es la de arriba. Cuando a un número le cambia la cuenta se mete su pareja nueva, y la vieja se tira cuando llega arriba.
# Las veces van en negativo, para que salga antes la mayor y, en un empate, gane el número menor.
from heapq import heappush, heappop


def cambia(x, cuanto):
    veces[x] = veces.get(x, 0) + cuanto
    heappush(orden, (-veces[x], x))


n, k = map(int, input().split())
v = list(map(int, input().split()))
veces, orden = {}, []
for i in range(n):
    cambia(v[i], 1)
    if i >= k:
        cambia(v[i - k], -1)
    if i >= k - 1:
        while -orden[0][0] != veces[orden[0][1]]:
            heappop(orden)
        print(orden[0][1], end=" ")
print()
