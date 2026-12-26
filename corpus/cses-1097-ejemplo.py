"""---
titulo: Quitar de los extremos
problema: https://cses.fi/problemset/task/1097
original: Removal Game
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  dp: rejilla  # 2d dos_indices list seguidos
entrada: |
  5
  4 5 1 3 8
salida: |
  13
---"""
# dp[i][j]: cuánto saca de ventaja el que juega cuando quedan los de i a j. Lo que gana el otro después,
# se resta.
n = int(input())
a = list(map(int, input().split()))
dp = [[0] * n for _ in range(n)]
for i in range(n - 1, -1, -1):
    dp[i][i] = a[i]
    for j in range(i + 1, n):
        dp[i][j] = max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1])
print((sum(a) + dp[0][n - 1]) // 2)
