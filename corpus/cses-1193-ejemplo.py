"""---
titulo: Laberinto
problema: https://cses.fi/problemset/task/1193
original: Labyrinth
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  dx: oculta  # 1d desplaza fija list
  dy: oculta  # 1d desplaza fija list
  dist: rejilla  # 2d dos_indices list
  por: rejilla  # 2d dos_indices list
  q: cola  # 2d crece deque mengua parejas
  letras: lista  # 1d crece list no_enteros
entrada: |
  5 7
  #A..#..
  ..#.#.#
  #.#...B
  #...#.#
  ###....
salida: |
  YES
  7
  RRDDRRR
---"""
# Un BFS sobre las casillas: los vecinos son las cuatro de al lado. Se apunta con qué movimiento se llegó
# a cada una; al alcanzar B, el camino sale deshaciendo los movimientos hasta A.
from collections import deque


def camino(x, y):                           # de aquí a A, deshaciendo los movimientos
    letras = []
    while g[x][y] != "A":
        d = por[x][y]
        letras.append("DURL"[d])
        x -= dx[d]
        y -= dy[d]
    return "".join(reversed(letras))


n, m = map(int, input().split())
g = [input() for _ in range(n)]
dx, dy = [1, -1, 0, 0], [0, 0, 1, -1]
dist = [[-1] * m for _ in range(n)]
por = [[-1] * m for _ in range(n)]          # por[x][y]: con qué movimiento se llegó
q = deque()
for i in range(n):
    for j in range(m):
        if g[i][j] == "A":
            q.append((i, j))
            dist[i][j] = 0
while q:
    x, y = q.popleft()
    if g[x][y] == "B":
        res = camino(x, y)
        print("YES")
        print(len(res))
        print(res)
        break
    for d in range(4):
        nx, ny = x + dx[d], y + dy[d]
        if nx < 0 or ny < 0 or nx >= n or ny >= m:
            continue
        if g[nx][ny] == "#" or dist[nx][ny] != -1:
            continue
        dist[nx][ny] = dist[x][y] + 1
        por[nx][ny] = d
        q.append((nx, ny))
else:
    print("NO")
