"""---
titulo: Cuadrados de una sola letra
problema: https://cses.fi/problemset/task/3413
original: Filled Subgrid Count I
tema: dp
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  dp: rejilla  # 2d dos_indices list
  cuantos: lista  # 1d cuenta list
entrada: |
  4 2
  AABB
  AAAB
  AAAB
  BAAA
salida: |
  15
  5
---"""
# dp[i][j]: el lado del cuadrado más grande de una sola letra que acaba en esa casilla. Si la de arriba,
# la de la izquierda y la de la esquina tienen la misma, es uno más que el menor de los tres. Y ahí acaban
# tantos cuadrados como mide el lado.
n, k = map(int, input().split())
g = [input() for _ in range(n)]
dp = [[1] * n for _ in range(n)]
cuantos = [0] * k
for i in range(n):
    for j in range(n):
        c = g[i][j]
        if i > 0 and j > 0 and g[i - 1][j] == g[i][j - 1] == g[i - 1][j - 1] == c:
            dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
        cuantos[ord(c) - ord("A")] += dp[i][j]
print(*cuantos, sep="\n")
