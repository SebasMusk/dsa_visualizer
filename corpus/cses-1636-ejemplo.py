"""---
titulo: Monedas sin importar el orden
problema: https://cses.fi/problemset/task/1636
original: Coin Combinations II
tema: dp
nivel: 2
autor: ejemplo
vistas:
  monedas: lista  # 1d fija list
  formas: lista  # 1d list
entrada: |
  3 9
  2 3 5
salida: |
  3
---"""
# Moneda a moneda: al mirar la de valor c, solo se añaden maneras que acaban en ella. Así 2 + 3 y 3 + 2
# cuentan una vez.
MOD = 10**9 + 7
n, x = map(int, input().split())
monedas = list(map(int, input().split()))
formas = [0] * (x + 1)
formas[0] = 1
for c in monedas:
    for s in range(c, x + 1):
        formas[s] = (formas[s] + formas[s - c]) % MOD
print(formas[x])
