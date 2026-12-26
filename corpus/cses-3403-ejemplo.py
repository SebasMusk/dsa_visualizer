"""---
titulo: Subsecuencia común más larga
problema: https://cses.fi/problemset/task/3403
original: Longest Common Subsequence
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  b: lista  # 1d fija list
  dp: rejilla  # 2d dos_indices list
  comun: lista  # 1d crece list
entrada: |
  6 5
  3 1 3 2 7 4
  1 5 3 7 4
salida: |
  4
  1 3 7 4
---"""
# Si los últimos son iguales, se emparejan; si no, sobra uno de los dos. Luego se desanda para saber
# cuáles eran.
n, m = map(int, input().split())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
dp = [[0] * (m + 1) for _ in range(n + 1)]
for i in range(1, n + 1):
    for j in range(1, m + 1):
        if a[i - 1] == b[j - 1]:
            dp[i][j] = dp[i - 1][j - 1] + 1
        else:
            dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
comun = []
i, j = n, m
while i > 0 and j > 0:
    if a[i - 1] == b[j - 1]:
        comun.append(a[i - 1])
        i -= 1
        j -= 1
    elif dp[i - 1][j] >= dp[i][j - 1]:
        i -= 1
    else:
        j -= 1
comun.reverse()
print(len(comun))
print(*comun)
