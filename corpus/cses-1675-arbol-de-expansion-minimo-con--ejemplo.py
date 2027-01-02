"""---
titulo: Árbol de expansión mínimo con Prim
problema: https://cses.fi/problemset/task/1675
original: Road Reparation
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dentro: lista  # 1d list no_enteros
  pq: monticulo  # 2d heapq parejas tuple_list
entrada: |
  5 6
  1 2 3
  2 3 5
  2 4 2
  3 4 8
  5 1 7
  5 4 4
salida: |
  14
---"""
# El árbol crece desde el nodo 1: cada vez entra la arista más barata que sale de él.
from heapq import heappush, heappop

n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, c = map(int, input().split())
    adj[a].append((b, c))
    adj[b].append((a, c))
dentro = [False] * (n + 1)
pq = [(0, 1)]
total = cuantos = 0
while pq:
    c, u = heappop(pq)
    if dentro[u]:
        continue
    dentro[u] = True
    total += c
    cuantos += 1
    for v, w in adj[u]:
        if not dentro[v]:
            heappush(pq, (w, v))
print(total if cuantos == n else "IMPOSSIBLE")
