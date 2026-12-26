"""---
titulo: Distancia de edición
problema: https://cses.fi/problemset/task/1639
original: Edit Distance
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: texto  # fija str texto
  b: texto  # fija str texto
  dp: rejilla  # 2d dos_indices list
entrada: |
  gato
  patos
salida: |
  2
---"""
# dp[i][j]: lo que cuesta convertir las i primeras letras de una en las j primeras de la otra. La última
# letra se quita, se añade, se cambia o, si ya es igual, se deja gratis.
a, b = input(), input()
n, m = len(a), len(b)
dp = [[0] * (m + 1) for _ in range(n + 1)]
for i in range(n + 1):
    for j in range(m + 1):
        if i == 0 or j == 0:
            dp[i][j] = i + j
        else:
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
print(dp[n][m])
