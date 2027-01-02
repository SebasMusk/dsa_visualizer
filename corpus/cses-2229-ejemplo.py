"""---
titulo: Cuántas permutaciones tienen k inversiones
problema: https://cses.fi/problemset/task/2229
original: Permutation Inversions
tema: dp
nivel: 2
autor: ejemplo
vistas:
  dp: lista  # 1d list
  nuevo: lista  # 1d crece list
entrada: |
  5 4
salida: |
  20
---"""
# Al meter el número i entre los i - 1 anteriores, que son menores, se crean de 0 a i - 1 inversiones, según dónde se ponga. dp[k] nuevo es la suma de los i últimos dp hasta k: una
# ventana que se desliza.
MOD = 10**9 + 7
n, k = map(int, input().split())
dp = [1] + [0] * k
for i in range(2, n + 1):
    nuevo = []
    ventana = 0
    for j in range(k + 1):
        ventana += dp[j]
        if j >= i:
            ventana -= dp[j - i]
        nuevo.append(ventana % MOD)
    dp = nuevo
print(dp[k])
