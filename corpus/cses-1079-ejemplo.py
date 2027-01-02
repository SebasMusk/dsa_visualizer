"""---
titulo: Números combinatorios con factoriales
problema: https://cses.fi/problemset/task/1079
original: Binomial Coefficients
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  piden: lista  # 2d fija parejas tuple_list
  fact: lista  # 1d list
  inv: lista  # 1d list
entrada: |
  3
  5 3
  8 1
  9 5
salida: |
  10
  8
  126
---"""
# C(n, k) = n! / (k! · (n-k)!). Dividir con módulo es multiplicar por el inverso, y el de n! se saca con
# una potencia.
MOD = 10**9 + 7
q = int(input())
piden = [tuple(map(int, input().split())) for _ in range(q)]
N = max(n for n, k in piden)                # hasta qué factorial hace falta
fact, inv = [1] * (N + 1), [1] * (N + 1)
for i in range(1, N + 1):
    fact[i] = fact[i - 1] * i % MOD
inv[N] = pow(fact[N], MOD - 2, MOD)
for i in range(N, 0, -1):
    inv[i - 1] = inv[i] * i % MOD
for n, k in piden:
    print(fact[n] * inv[k] % MOD * inv[n - k] % MOD)
