"""---
titulo: Cuántos caminos mínimos hay
problema: https://cses.fi/problemset/task/1202
original: Investigation
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  formas: lista  # 1d list
  menos: lista  # 1d list
  mas: lista  # 1d list
  pq: monticulo  # 2d heapq parejas tuple_list
entrada: |
  5 6
  1 2 2
  1 3 4
  2 3 2
  3 5 1
  2 4 1
  4 5 2
salida: |
  5 3 2 3
---"""
# Dijkstra que además lleva, para cada nodo: cuántos caminos mínimos llegan, y el que menos y el que más
# aristas tiene.
from heapq import heappush, heappop

MOD = 10**9 + 7
n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, c = map(int, input().split())
    adj[a].append((b, c))
dist = [float("inf")] * (n + 1)
formas, menos, mas = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
dist[1], formas[1] = 0, 1
pq = [(0, 1)]
while pq:
    d, u = heappop(pq)
    if d > dist[u]:
        continue
    for v, w in adj[u]:
        if d + w < dist[v]:                 # uno mejor: lo anterior ya no cuenta
            dist[v] = d + w
            formas[v] = formas[u]
            menos[v] = menos[u] + 1
            mas[v] = mas[u] + 1
            heappush(pq, (dist[v], v))
        elif d + w == dist[v]:              # otro igual de bueno
            formas[v] = (formas[v] + formas[u]) % MOD
            menos[v] = min(menos[v], menos[u] + 1)
            mas[v] = max(mas[v], mas[u] + 1)
print(dist[n], formas[n], menos[n], mas[n])
