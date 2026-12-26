"""---
titulo: Mochila
problema: https://cses.fi/problemset/task/1158
original: Book Shop
tema: dp
nivel: 2
autor: ejemplo
vistas:
  h: lista  # 1d fija list
  s: lista  # 1d fija list
  dp: rejilla  # 2d dos_indices list
entrada: |
  4 10
  4 8 5 3
  5 12 8 1
salida: |
  13
---"""
# dp[i][j]: lo más que se consigue con los i primeros libros y j monedas. El libro i se deja (lo mismo que
# sin él) o se compra: entonces quedan j menos su precio para los de antes.
n, W = map(int, input().split())
h = list(map(int, input().split()))
s = list(map(int, input().split()))
dp = [[0] * (W + 1) for _ in range(n + 1)]
for i in range(1, n + 1):
    for j in range(W + 1):
        dp[i][j] = dp[i - 1][j]
        if j >= h[i - 1]:
            dp[i][j] = max(dp[i][j], dp[i - 1][j - h[i - 1]] + s[i - 1])
print(dp[n][W])
