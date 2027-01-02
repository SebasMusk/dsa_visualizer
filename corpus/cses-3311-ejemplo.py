"""---
titulo: Volver a pintar una rejilla
problema: https://cses.fi/problemset/task/3311
original: Grid Coloring I
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  g: rejilla  # 2d dos_indices list
entrada: |
  3 4
  AABB
  CCDD
  ABCD
salida: |
  BCAC
  DACA
  BCAC
---"""
# Como en un tablero de ajedrez: en las casillas blancas solo se usan A y B, y en las negras, C y D. Así
# dos vecinas nunca coinciden, y en cada una siempre queda un color distinto del que tenía.
n, m = map(int, input().split())
g = [list(input()) for _ in range(n)]
for i in range(n):
    for j in range(m):
        if (i + j) % 2 == 0:
            g[i][j] = "B" if g[i][j] == "A" else "A"
        else:
            g[i][j] = "D" if g[i][j] == "C" else "C"
for fila in g:
    print("".join(fila))
