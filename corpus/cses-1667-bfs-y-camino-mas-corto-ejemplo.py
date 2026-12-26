"""---
titulo: BFS y camino más corto
problema: https://cses.fi/problemset/task/1667
original: Message Route
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: lista  # 1d list
  padre: lista  # 1d list salta
  q: cola  # 1d crece deque mengua
  path: lista  # 1d crece list
entrada: |
  6 7
  1 2
  1 3
  2 4
  3 4
  3 5
  4 6
  5 6
salida: |
  4
  1 2 4 6
---"""
# El BFS mira primero a los que están a un paso, luego a los de dos… Cuando llega a uno por primera vez,
# ese es el camino más corto. Apuntando desde dónde se llegó a cada uno, el camino sale volviendo desde el
# final.
from collections import deque

n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
dist = [-1] * (n + 1)
padre = [0] * (n + 1)
q = deque([1])
dist[1] = 0
while q:
    u = q.popleft()
    for v in adj[u]:
        if dist[v] != -1:
            continue
        dist[v] = dist[u] + 1
        padre[v] = u
        q.append(v)
if dist[n] == -1:
    print("IMPOSSIBLE")
else:
    path = []
    x = n
    while x != 0:
        path.append(x)
        x = padre[x]
    path.reverse()
    print(len(path))
    print(*path)
