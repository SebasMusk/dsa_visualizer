"""---
titulo: Rellenar los huecos de una lista
problema: https://cses.fi/problemset/task/1746
original: Array Description
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  dp: rejilla  # 2d dos_indices list
entrada: |
  6 5
  0 2 0 0 4 0
salida: |
  27
---"""
# dp[i][x]: maneras de rellenar hasta i si en i va x. El anterior solo puede ser x - 1, x o x + 1.
MOD = 10**9 + 7
n, m = map(int, input().split())
a = list(map(int, input().split()))
dp = [[0] * (m + 2) for _ in range(n)]      # las columnas 0 y m + 1, siempre a cero
for i in range(n):
    for x in range(1, m + 1):
        if a[i] != 0 and a[i] != x:
            continue
        if i == 0:
            dp[i][x] = 1
        else:
            dp[i][x] = (dp[i - 1][x - 1] + dp[i - 1][x] + dp[i - 1][x + 1]) % MOD
print(sum(dp[n - 1]) % MOD)
