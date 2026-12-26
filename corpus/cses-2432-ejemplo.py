"""---
titulo: Una rejilla con tantas marcas por fila y por columna
problema: https://cses.fi/problemset/task/2432
original: Grid Puzzle I
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  fila: lista  # 1d fija list
  falta: lista  # 1d list
  g: rejilla  # 2d dos_indices list
  columnas: lista  # 1d list
entrada: |
  4
  2 1 3 2
  3 1 2 2
salida: |
  X.X.
  X...
  XX.X
  ..XX
---"""
# Fila a fila, las marcas van a las columnas a las que más les faltan. Si a alguna fila no le llegan las
# columnas, o al final a una columna le falta, no se puede de ninguna manera.
n = int(input())
fila = list(map(int, input().split()))
falta = list(map(int, input().split()))
g = [["."] * n for _ in range(n)]
bien = True
for f in range(n):
    columnas = sorted(range(n), key=lambda c: -falta[c])
    for c in columnas[:fila[f]]:
        if falta[c] == 0:
            bien = False
        g[f][c] = "X"
        falta[c] -= 1
if bien and not any(falta):
    for s in g:
        print("".join(s))
else:
    print(-1)
