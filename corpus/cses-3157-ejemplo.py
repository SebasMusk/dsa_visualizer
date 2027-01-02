"""---
titulo: En cuántas pasadas se recogen
problema: https://cses.fi/problemset/task/3157
original: Collecting Numbers Distribution
tema: dp
nivel: 2
autor: ejemplo
vistas:
  dp: lista  # 1d list
  nuevo: lista  # 1d cuenta list
entrada: |
  5
salida: |
  1
  26
  66
  26
  1
---"""
# Hace falta otra pasada cada vez que i + 1 está a la izquierda de i. Al meter el siguiente número entre los que hay: si va detrás de su anterior no cambia nada, y si va delante, una
# pasada más… Contando los huecos sale la tabla de los números de Euler.
MOD = 10**9 + 7
n = int(input())
dp = [1]                                # dp[k]: con k + 1 pasadas
for i in range(2, n + 1):
    nuevo = [0] * i
    for k in range(i):
        if k < i - 1:
            nuevo[k] += (k + 1) * dp[k]
        if k > 0:
            nuevo[k] += (i - k) * dp[k - 1]
        nuevo[k] %= MOD
    dp = nuevo
print(*dp, sep="\n")
