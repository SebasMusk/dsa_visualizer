"""---
titulo: Caminos en una rejilla con trampas
problema: https://cses.fi/problemset/task/1638
original: Grid Paths I
tema: dp
nivel: 1
autor: ejemplo
vistas:
  mapa: rejilla  # dos_indices fija list textos
  caminos: rejilla  # 2d cuenta dos_indices list
entrada: |
  5
  .....
  .*...
  ...*.
  *....
  .....
salida: |
  13
---"""
# A cada casilla se llega desde arriba o desde la izquierda.
MOD = 10**9 + 7
n = int(input())
mapa = [input() for _ in range(n)]
caminos = [[0] * n for _ in range(n)]
for i in range(n):
    for j in range(n):
        if mapa[i][j] == "*":
            continue
        if i == 0 and j == 0:
            caminos[i][j] = 1
        if i > 0:
            caminos[i][j] += caminos[i - 1][j]
        if j > 0:
            caminos[i][j] += caminos[i][j - 1]
        caminos[i][j] %= MOD
print(caminos[n - 1][n - 1])
