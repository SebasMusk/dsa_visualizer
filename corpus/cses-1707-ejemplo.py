"""---
titulo: El ciclo más corto
problema: https://cses.fi/problemset/task/1707
original: Graph Girth
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: lista  # 1d list raiz_negativa
  padre: lista  # 1d list
  q: cola  # 1d crece deque mengua
entrada: |
  6 7
  1 2
  2 3
  3 4
  4 1
  4 5
  5 6
  6 3
salida: |
  4
---"""
# Un BFS desde cada nodo. Cuando se llega a uno que ya tenía distancia por otro lado, se ha cerrado un
# ciclo: lo que mide es la suma de las dos distancias más uno. Desde un nodo del ciclo más corto sale
# justo él.
from collections import deque

n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
INF = 10**9
mejor = INF
for s in range(1, n + 1):
    dist, padre = [-1] * (n + 1), [0] * (n + 1)
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in ady[u]:
            if dist[v] < 0:
                dist[v] = dist[u] + 1
                padre[v] = u
                q.append(v)
            elif v != padre[u]:
                mejor = min(mejor, dist[u] + dist[v] + 1)
print(mejor if mejor < INF else -1)
