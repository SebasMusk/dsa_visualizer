"""---
titulo: Torneos según sus grupos
problema: https://cses.fi/problemset/task/3232
original: Tournament Graph Distribution
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  torneos: lista  # 1d fija list
  fuertes: lista  # 1d list
  dp: rejilla  # 2d cuenta dos_indices list
entrada: |
  4
salida: |
  24
  16
  0
  24
---"""
# En un torneo, los grupos en los que todos se alcanzan se ordenan en fila: los del primero ganan a todos
# los demás. fuertes[n]: torneos de n con un solo grupo, que son todos menos los que tienen un primer
# grupo más pequeño. Y con k grupos, el primero y k - 1 detrás.
MOD = 10**9 + 7
n = int(input())
c = [[1] + [0] * n for _ in range(n + 1)]
for i in range(1, n + 1):
    for j in range(1, i + 1):
        c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD
torneos = [pow(2, m * (m - 1) // 2, MOD) for m in range(n + 1)]
fuertes = [0] * (n + 1)
for m in range(1, n + 1):
    fuertes[m] = torneos[m]
    for i in range(1, m):
        fuertes[m] -= c[m][i] * fuertes[i] % MOD * torneos[m - i]
    fuertes[m] %= MOD
dp = [[0] * (n + 1) for _ in range(n + 1)]
dp[0][0] = 1
for k in range(1, n + 1):
    for m in range(k, n + 1):
        for i in range(1, m + 1):
            dp[k][m] += c[m][i] * fuertes[i] % MOD * dp[k - 1][m - i]
        dp[k][m] %= MOD
    print(dp[k][n])
