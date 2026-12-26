"""---
titulo: Los k viajes más baratos
problema: https://cses.fi/problemset/task/1196
original: Flight Routes
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  veces: lista  # 1d cuenta list
  pq: monticulo  # 2d heapq parejas tuple_list
entrada: |
  4 6 3
  1 2 1
  1 3 3
  2 3 2
  2 4 6
  3 2 8
  3 4 1
salida: |
  4 4 7
---"""
# Dijkstra, pero dejando entrar k veces en cada ciudad: la primera vez que se sale de ella es por el
# camino más barato; la segunda, por el segundo… A la k + 1 ya no hace falta seguir.
from heapq import heappush, heappop

n, m, k = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, c = map(int, input().split())
    g[a].append((b, c))
veces = [0] * (n + 1)
pq = [(0, 1)]
while veces[n] < k:
    d, u = heappop(pq)
    veces[u] += 1
    if veces[u] > k:
        continue
    if u == n:
        print(d, end=" ")
    for v, w in g[u]:
        heappush(pq, (d + w, v))
print()
