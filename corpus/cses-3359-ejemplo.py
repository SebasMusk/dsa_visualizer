"""---
titulo: El camino con la palabra más pequeña
problema: https://cses.fi/problemset/task/3359
original: Minimal Grid Path
tema: dp
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  sigue: rejilla  # 2d dos_indices list
  llegan: lista  # 2d crece parejas tuple_list
entrada: |
  4
  AACA
  BABC
  ABDA
  AACA
salida: |
  AAABACA
---"""
# Se avanza por diagonales con todas las casillas empatadas a la vez: de las que se alcanzan en un paso,
# solo siguen las que tienen la letra menor. Así nunca hace falta comparar palabras enteras.
n = int(input())
g = [input() for _ in range(n)]
sigue = [[False] * n for _ in range(n)]
sigue[0][0] = True
palabra = g[0][0]
for d in range(1, 2 * n - 1):
    llegan = []
    for i in range(max(0, d - n + 1), min(d, n - 1) + 1):
        j = d - i
        if i > 0 and sigue[i - 1][j] or j > 0 and sigue[i][j - 1]:
            llegan.append((i, j))
    menor = min(g[i][j] for i, j in llegan)
    palabra += menor
    for i, j in llegan:
        if g[i][j] == menor:
            sigue[i][j] = True
print(palabra)
