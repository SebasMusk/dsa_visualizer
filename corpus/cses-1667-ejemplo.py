"""---
titulo: BFS con diccionarios
problema: https://cses.fi/problemset/task/1667
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # fila_crece map mapa_listas recorre_fila vecinos
  parent: mapa  # map mapa salta
  queue: cola  # 1d crece deque mengua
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
from collections import defaultdict, deque

n, m = map(int, input().split())
adj = defaultdict(list)
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)

parent = {1: None}
queue = deque([1])
while queue:
    u = queue.popleft()
    for v in adj[u]:
        if v not in parent:
            parent[v] = u
            queue.append(v)

if n not in parent:
    print("IMPOSSIBLE")
else:
    path = []
    cur = n
    while cur:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    print(len(path))
    print(*path)
