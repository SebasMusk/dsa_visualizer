"""---
titulo: Cuántas partidas acaban a a b
problema: https://cses.fi/problemset/task/3400
original: Raab Game II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  piden: lista  # 2d fija tuple_list
  dp: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
  fact: lista  # 1d list
entrada: |
  3
  4 2 1
  3 0 0
  2 2 1
salida: |
  96
  6
  0
---"""
# El orden del primero da igual: n! maneras. Fijado, el otro es una permutación sin puntos fijos entre las
# que no empatan. dp[m][a]: permutaciones de m sin puntos fijos con a que suben. El último se mete en
# medio de una que sube, de una que baja, o hace pareja con otro.
MOD = 10**9 + 7
piden = [tuple(map(int, input().split())) for _ in range(int(input()))]
N = max(n for n, a, b in piden)
dp = [[0] * (N + 1) for _ in range(N + 1)]
dp[0][0] = 1
for m in range(2, N + 1):
    for a in range(1, m):
        dp[m][a] = (a * dp[m - 1][a] + (m - a) * dp[m - 1][a - 1] + (m - 1) * dp[m - 2][a - 1]) % MOD
c = [[1] + [0] * N for _ in range(N + 1)]       # el triángulo de Pascal
fact = [1] * (N + 1)
for i in range(1, N + 1):
    fact[i] = fact[i - 1] * i % MOD
    for j in range(1, i + 1):
        c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD
for n, a, b in piden:
    if a + b > n:
        print(0)
    else:
        print(c[n][a + b] * dp[a + b][a] * fact[n] % MOD)
