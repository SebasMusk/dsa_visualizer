"""---
titulo: Del código de Prüfer al árbol
problema: https://cses.fi/problemset/task/1134
original: Prüfer Code
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  codigo: lista  # 1d fija list
  veces: lista  # 1d cuenta list
  hojas: monticulo  # 1d heapq identidad list
entrada: |
  6
  3 1 3 5
salida: |
  2 3
  4 1
  1 3
  3 5
  5 6
---"""
# Cada nodo sale en el código tantas veces como vecinos tiene, menos una. Así se sabe quiénes son hojas:
# la menor va unida al primero del código. Se quitan las dos cosas, y puede que aparezca una hoja nueva.
from heapq import heappush, heappop

n = int(input())
codigo = list(map(int, input().split()))
veces = [0] * (n + 1)
for x in codigo:
    veces[x] += 1
hojas = [u for u in range(1, n + 1) if veces[u] == 0]      # en orden: ya es un montículo
for x in codigo:
    hoja = heappop(hojas)
    print(hoja, x)
    veces[x] -= 1
    if veces[x] == 0:
        heappush(hojas, x)
print(heappop(hojas), heappop(hojas))       # las dos últimas, entre sí
