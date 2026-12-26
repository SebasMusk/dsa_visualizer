"""---
titulo: El salto del caballo
problema: https://cses.fi/problemset/task/3217
original: Knight Moves Grid
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  SALTOS: oculta  # 2d desplaza fija parejas tuple_list
  dist: rejilla  # 2d dos_indices list
  cola: cola  # 2d crece deque mengua parejas
entrada: |
  5
salida: |
  0 3 2 3 2
  3 4 1 2 3
  2 1 4 3 2
  3 2 3 2 3
  2 3 2 3 4
---"""
# BFS en un tablero: las casillas son los nodos y los saltos del caballo, las aristas.
from collections import deque
n = int(input())
SALTOS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
dist = [[-1] * n for _ in range(n)]
dist[0][0] = 0
cola = deque([(0, 0)])
while cola:
    i, j = cola.popleft()
    for di, dj in SALTOS:
        ni, nj = i + di, j + dj
        if 0 <= ni < n and 0 <= nj < n and dist[ni][nj] == -1:
            dist[ni][nj] = dist[i][j] + 1
            cola.append((ni, nj))
for fila in dist:
    print(*fila)
