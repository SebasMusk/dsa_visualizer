"""---
titulo: Tapar casillas sin partir el laberinto
problema: https://codeforces.com/problemset/problem/377/A
original: Maze
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  mapa: rejilla  # 2d dos_indices list
  libres: lista  # 2d fija parejas tuple_list
  cola: cola  # 2d crece deque mengua parejas
  visto: lista  # 2d crece parejas set
entrada: |
  4 5 4
  #...#
  ..#..
  .##..
  ....#
salida: |
  #...#
  ..#..
  .##.X
  .XXX#
---"""
# Lo que visita una búsqueda siempre está unido. Se visitan todas las casillas libres menos k, y se tapan las que faltan.
from collections import deque

n, m, k = map(int, input().split())
mapa = [list(input()) for _ in range(n)]
libres = [(i, j) for i in range(n) for j in range(m) if mapa[i][j] == "."]
cola = deque([libres[0]])
visto = {libres[0]}
while cola:
    i, j = cola.popleft()
    for ni, nj in (i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1):
        if len(visto) == len(libres) - k:
            break
        if 0 <= ni < n and 0 <= nj < m and mapa[ni][nj] == "." and (ni, nj) not in visto:
            visto.add((ni, nj))
            cola.append((ni, nj))
for i, j in libres:
    if (i, j) not in visto:
        mapa[i][j] = "X"
for fila in mapa:
    print("".join(fila))
