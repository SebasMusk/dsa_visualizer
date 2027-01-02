"""---
titulo: Romper los menos muros posibles: BFS 0-1
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  mapa: rejilla  # dos_indices fija list textos
  dist: rejilla  # 2d dos_indices list
  cola: cola  # 2d crece deque mengua parejas
entrada: |
  4 5
  .#...
  .#.#.
  .##..
  ...#.
salida: |
  1
---"""
# Pisar un hueco cuesta 0 y romper un muro, 1. Con dos costes no hace falta un montículo: lo que cuesta 0
# entra por delante de la cola y lo que cuesta 1, por detrás.
from collections import deque

n, m = map(int, input().split())
mapa = [input() for _ in range(n)]
dist = [[99] * m for _ in range(n)]
dist[0][0] = 0
cola = deque([(0, 0)])
while cola:
    i, j = cola.popleft()
    for di, dj in (0, 1), (1, 0), (0, -1), (-1, 0):
        ni, nj = i + di, j + dj
        if ni < 0 or nj < 0 or ni == n or nj == m:
            continue
        muro = 1 if mapa[ni][nj] == "#" else 0
        if dist[i][j] + muro >= dist[ni][nj]:
            continue
        dist[ni][nj] = dist[i][j] + muro
        if muro:
            cola.append((ni, nj))
        else:
            cola.appendleft((ni, nj))
print(dist[n - 1][m - 1])
