"""---
titulo: Flujo máximo con BFS: Edmonds-Karp
problema: https://cses.fi/problemset/task/1694
original: Download Speed
tema: flujos
nivel: 2
autor: ejemplo
vistas:
  cap: matriz  # 2d cuenta dos_indices list matriz
  padre: lista  # 1d list
  q: cola  # 1d crece deque mengua
  camino: lista  # 1d crece list
entrada: |
  4 5
  1 2 3
  2 4 2
  1 3 4
  3 4 5
  2 3 3
salida: |
  7
---"""
# Mientras haya un camino con hueco de 1 a n, se manda por él todo lo que quepa. cap[v][u] crece lo mismo
# que baja cap[u][v]: así, un camino posterior puede deshacer lo hecho.
from collections import deque


def busca():                                # desde quién se llega a cada uno, mientras quede hueco
    padre = [0] * (n + 1)
    padre[1] = 1
    q = deque([1])
    while q and not padre[n]:
        u = q.popleft()
        for v in range(1, n + 1):
            if padre[v] == 0 and cap[u][v] > 0:
                padre[v] = u
                q.append(v)
    return padre


n, m = map(int, input().split())
cap = [[0] * (n + 1) for _ in range(n + 1)]
for _ in range(m):
    a, b, c = map(int, input().split())
    cap[a][b] += c
total = 0
padre = busca()
while padre[n]:
    camino = [n]
    while camino[-1] != 1:
        camino.append(padre[camino[-1]])
    cabe = min(cap[padre[v]][v] for v in camino[:-1])
    for v in camino[:-1]:
        cap[padre[v]][v] -= cabe
        cap[v][padre[v]] += cabe
    total += cabe
    padre = busca()
print(total)
