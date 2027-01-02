"""---
titulo: Un torneo en el que cada uno juega lo que quiere
problema: https://cses.fi/problemset/task/1697
original: Chess Tournament
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  cola: monticulo  # 2d heapq parejas tuple_list
  rivales: lista  # 2d parejas tuple_list
  partidas: lista  # 2d crece parejas tuple_list
entrada: |
  5
  3 2 2 1 2
salida: |
  5
  1 2
  1 3
  1 5
  2 3
  4 5
---"""
# Havel y Hakimi: el que más partidas quiere, contra los que más quieren de los demás. Si hay alguna solución, también la hay así.
import heapq

n = int(input())
x = list(map(int, input().split()))
cola = [(-v, i + 1) for i, v in enumerate(x) if v > 0]
heapq.heapify(cola)
partidas = []
while cola:
    v, a = heapq.heappop(cola)
    if len(cola) < -v:              # no quedan rivales para todas
        partidas = None
        break
    rivales = [heapq.heappop(cola) for _ in range(-v)]
    for w, b in rivales:
        partidas.append((a, b))
        if w + 1 < 0:
            heapq.heappush(cola, (w + 1, b))
if partidas is None:
    print("IMPOSSIBLE")
else:
    print(len(partidas))
    for a, b in partidas:
        print(a, b)
