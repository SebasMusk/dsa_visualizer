"""---
titulo: Cadenas que contienen un trozo dado
problema: https://cses.fi/problemset/task/1112
original: Required Substring
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  p: texto  # fija str texto
  sig: rejilla  # 2d dos_indices filas_ajenas list recorre_fila salta2
  dp: lista  # 1d list
  otra: lista  # 1d cuenta list
entrada: |
  4
  ABA
salida: |
  52
---"""
# Al escribir letra a letra basta saber cuántas del principio del trozo se llevan seguidas (KMP). dp[j]
# dice de cuántas maneras se llevan j; con las m ya está dentro, y lo que venga detrás da igual.
MOD = 10**9 + 7
n = int(input())
p = input()
m = len(p)
sig = [[0] * 26 for _ in range(m + 1)]      # sig[j][c]: llevando j, cuántas se llevan al escribir c
borde = 0
for j in range(m):
    letra = ord(p[j]) - ord("A")
    if j > 0:
        sig[j] = sig[borde][:]              # con una letra que no toca, como si se llevara solo el borde
        borde = sig[borde][letra]
    sig[j][letra] = j + 1
sig[m] = [m] * 26
dp = [1] + [0] * m
for i in range(n):
    otra = [0] * (m + 1)
    for j in range(m + 1):
        for k in sig[j]:
            otra[k] += dp[j]
    dp = [x % MOD for x in otra]
print(dp[m])
