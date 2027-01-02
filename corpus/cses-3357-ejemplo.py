"""---
titulo: ¿Se puede ir en exactamente x pasos?
problema: https://cses.fi/problemset/task/3357
original: Fixed Length Walk Queries
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: cubetas  # dos_indices filas_largas grupos map mapa_listas
  d: rejilla  # 2d dos_indices list
  cola: cola  # 2d crece deque mengua parejas
entrada: |
  4 4 5
  1 2
  2 3
  3 1
  3 4
  1 4 2
  1 4 1
  1 4 3
  1 1 3
  4 4 1
salida: |
  YES
  NO
  YES
  YES
  NO
---"""
# Se puede perder el tiempo yendo y volviendo por una arista, de dos en dos pasos. Así que basta saber lo
# mínimo que se tarda en un número par y en uno impar de pasos: un BFS desde cada nodo en el que cada
# sitio cuenta dos veces.
from collections import deque


def bfs(a):
    d = [[INF, INF] for _ in range(n + 1)]
    d[a][0] = 0
    cola = deque([(a, 0)])
    while cola:
        u, par = cola.popleft()
        for v in ady[u]:
            if d[v][1 - par] == INF:
                d[v][1 - par] = d[u][par] + 1
                cola.append((v, 1 - par))
    return d


INF = 10**18
n, m, q = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
dist = {}                                   # dist[s][v]: en pares y en impares; se calcula la primera vez que hace falta
for _ in range(q):
    a, b, x = map(int, input().split())
    if a not in dist:
        dist[a] = bfs(a)
    print("YES" if dist[a][b][x % 2] <= x else "NO")
