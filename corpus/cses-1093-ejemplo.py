"""---
titulo: De cuántas maneras se parten en dos grupos iguales
problema: https://cses.fi/problemset/task/1093
original: Two Sets II
tema: dp
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d list
entrada: |
  7
salida: |
  4
---"""
# formas[s]: de cuántas maneras suman s algunos de los números ya vistos. Cada reparto sale dos veces: se deja n en un lado fijo.
MOD = 10**9 + 7
n = int(input())
total = n * (n + 1) // 2
if total % 2:
    print(0)
else:
    mitad = total // 2
    formas = [1] + [0] * mitad
    for x in range(1, n):
        for s in range(mitad, x - 1, -1):
            formas[s] = (formas[s] + formas[s - x]) % MOD
    print(formas[mitad])
