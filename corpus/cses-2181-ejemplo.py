"""---
titulo: Cubrir un tablero con fichas de dominó
problema: https://cses.fi/problemset/task/2181
original: Counting Tilings
tema: dp
nivel: 3
autor: ejemplo
vistas:
  dp: lista  # 1d list
  sig: lista  # 1d list
  otras: lista  # 1d crece list
entrada: |
  3 4
salida: |
  11
---"""
# Casilla a casilla. Los bits de mask dicen qué casillas de la frontera ya están tapadas por una ficha de
# antes.
MOD = 10**9 + 7
n, m = map(int, input().split())
dp = [0] * (1 << n)
dp[0] = 1
for j in range(m):
    for i in range(n):
        sig = [0] * (1 << n)
        for mask in range(1 << n):
            if dp[mask] == 0:
                continue
            if mask >> i & 1:                                   # ya estaba tapada
                otras = [mask ^ 1 << i]
            else:
                otras = [mask | 1 << i]                         # ficha tumbada, hacia la columna siguiente
                if i + 1 < n and not mask >> i + 1 & 1:
                    otras.append(mask | 1 << i + 1)             # ficha de pie
            for otra in otras:
                sig[otra] = (sig[otra] + dp[mask]) % MOD
        dp = sig
print(dp[0])
