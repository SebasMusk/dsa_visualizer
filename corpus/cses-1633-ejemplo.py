"""---
titulo: De cuántas maneras suman n unos dados
problema: https://cses.fi/problemset/task/1633
original: Dice Combinations
tema: dp
nivel: 1
autor: ejemplo
vistas:
  formas: lista  # 1d list
entrada: |
  8
salida: |
  125
---"""
# La última tirada puede ser un 1, un 2… o un 6: se suman las maneras de llegar a lo que falta.
MOD = 10**9 + 7
n = int(input())
formas = [0] * (n + 1)
formas[0] = 1
for s in range(1, n + 1):
    for dado in range(1, min(6, s) + 1):
        formas[s] = (formas[s] + formas[s - dado]) % MOD
print(formas[n])
