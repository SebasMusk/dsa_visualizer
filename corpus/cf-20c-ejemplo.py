"""---
titulo: Dijkstra, y por dónde se va
problema: https://codeforces.com/problemset/problem/20/C
original: Dijkstra?
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  padre: lista  # 1d list salta
  pq: monticulo  # 2d heapq parejas tuple_list
  camino: lista  # 1d crece list
entrada: |
  6 8
  1 2 4
  1 3 1
  3 2 2
  2 4 5
  3 4 9
  4 5 1
  3 5 10
  5 6 3
salida: |
  1 3 2 4 5 6
---"""
# Además de la distancia se apunta desde quién se llegó a cada uno. El camino sale volviendo desde el
# final.
from heapq import heappush, heappop

n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, w = map(int, input().split())
    adj[a].append((b, w))
    adj[b].append((a, w))
INF = float("inf")
dist = [INF] * (n + 1)
padre = [0] * (n + 1)
dist[1] = 0
pq = [(0, 1)]
while pq:
    d, u = heappop(pq)
    if d > dist[u]:
        continue
    for v, w in adj[u]:
        if d + w < dist[v]:
            dist[v] = d + w
            padre[v] = u
            heappush(pq, (dist[v], v))
if dist[n] == INF:
    print(-1)
else:
    camino = []
    u = n
    while u != 0:
        camino.append(u)
        u = padre[u]
    camino.reverse()
    print(*camino)
