"""---
titulo: Un vale de medio precio: Dijkstra con estado
problema: https://cses.fi/problemset/task/1195
original: Flight Discount
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: rejilla  # 2d dos_indices list
  pq: monticulo  # 2d heapq tuple_list
entrada: |
  4 5
  1 2 6
  2 3 2
  1 3 10
  3 4 4
  2 4 14
salida: |
  9
---"""
# Cada ciudad cuenta por dos: con el vale todavía (0) o ya gastado (1). Es Dijkstra en ese grafo doble.
from heapq import heappush, heappop

n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, c = map(int, input().split())
    adj[a].append((b, c))
INF = float("inf")
dist = [[INF, INF] for _ in range(n + 1)]
dist[1][0] = 0
pq = [(0, 1, 0)]
while pq:
    d, u, gastado = heappop(pq)
    if d > dist[u][gastado]:
        continue
    for v, c in adj[u]:
        if d + c < dist[v][gastado]:
            dist[v][gastado] = d + c
            heappush(pq, (d + c, v, gastado))
        if not gastado and d + c // 2 < dist[v][1]:
            dist[v][1] = d + c // 2
            heappush(pq, (d + c // 2, v, 1))
print(dist[n][1])
