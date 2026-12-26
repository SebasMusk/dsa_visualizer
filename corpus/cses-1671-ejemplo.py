"""---
titulo: Dijkstra
problema: https://cses.fi/problemset/task/1671
original: Shortest Routes I
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  pq: monticulo  # 2d heapq parejas tuple_list
entrada: |
  6 8
  1 2 7
  1 3 2
  3 2 3
  2 4 1
  3 4 8
  4 5 2
  3 5 9
  5 6 1
salida: |
  0 5 2 6 8 9
---"""
# Se va fijando la distancia del que está más cerca de todos los que esperan: como no hay aristas negativas, ya no puede mejorar. El montículo da siempre el más cercano. Si
# a uno se le ha mejorado después de entrar, lo que había dentro es viejo y se salta.
import heapq
import sys

input = sys.stdin.readline
n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, w = map(int, input().split())
    adj[a].append((b, w))

dist = [float("inf")] * (n + 1)
dist[1] = 0
pq = [(0, 1)]
while pq:
    d, u = heapq.heappop(pq)
    if d > dist[u]:
        continue
    for v, w in adj[u]:
        if d + w < dist[v]:
            dist[v] = d + w
            heapq.heappush(pq, (dist[v], v))
print(*dist[1:])
