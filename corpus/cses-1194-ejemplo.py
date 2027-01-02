"""---
titulo: Huir de los monstruos: BFS con varias salidas
problema: https://cses.fi/problemset/task/1194
original: Monsters
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  LETRA: texto  # fija str texto
  DF: oculta  # 1d desplaza fija list
  DC: oculta  # 1d desplaza fija list
  mapa: rejilla  # dos_indices fija list textos
  monstruo: rejilla  # 2d dos_indices list
  dist: rejilla  # 2d dos_indices list
  por: rejilla  # 2d dos_indices list
  q: cola  # 2d crece deque mengua parejas
  letras: lista  # 1d crece list no_enteros
entrada: |
  5 6
  ######
  #M..A#
  #.#..#
  #....#
  ###.##
salida: |
  YES
  4
  DDLD
---"""
# Primero, cuándo llega un monstruo a cada casilla: un BFS que empieza en todos a la vez. Luego, el
# nuestro: solo pisa casillas a las que llega antes que ellos.
from collections import deque


def camino(i, j):
    letras = []
    while por[i][j] != " ":
        d = LETRA.index(por[i][j])
        letras.append(LETRA[d])
        i -= DF[d]
        j -= DC[d]
    return "".join(reversed(letras))


LETRA = "UDLR"
DF, DC = [-1, 1, 0, 0], [0, 0, -1, 1]
n, m = map(int, input().split())
mapa = [input() for _ in range(n)]
INF = 10**9
monstruo = [[INF] * m for _ in range(n)]
dist = [[-1] * m for _ in range(n)]
por = [[" "] * m for _ in range(n)]
q = deque()
for i in range(n):
    for j in range(m):
        if mapa[i][j] == "M":
            monstruo[i][j] = 0
            q.append((i, j))
        if mapa[i][j] == "A":
            yo = (i, j)
while q:
    i, j = q.popleft()
    for d in range(4):
        ni, nj = i + DF[d], j + DC[d]
        if 0 <= ni < n and 0 <= nj < m and mapa[ni][nj] != "#" and monstruo[ni][nj] == INF:
            monstruo[ni][nj] = monstruo[i][j] + 1
            q.append((ni, nj))
q.append(yo)
dist[yo[0]][yo[1]] = 0
while q:
    i, j = q.popleft()
    if i == 0 or j == 0 or i == n - 1 or j == m - 1:
        res = camino(i, j)
        print("YES")
        print(len(res))
        print(res)
        break
    for d in range(4):
        ni, nj = i + DF[d], j + DC[d]
        if mapa[ni][nj] != "#" and dist[ni][nj] == -1 and dist[i][j] + 1 < monstruo[ni][nj]:
            dist[ni][nj] = dist[i][j] + 1
            por[ni][nj] = LETRA[d]
            q.append((ni, nj))
else:
    print("NO")
