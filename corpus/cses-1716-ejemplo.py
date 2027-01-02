"""---
titulo: Repartir manzanas: estrellas y barras
problema: https://cses.fi/problemset/task/1716
original: Distributing Apples
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  fact: lista  # 1d list
entrada: |
  3 4
salida: |
  15
---"""
# Repartir m manzanas entre n niños es colocar n - 1 barras entre m estrellas: C(n + m - 1, m). Son tres
# factoriales, y dividir con módulo es multiplicar por el inverso, que sale con una potencia.
MOD = 10**9 + 7
n, m = map(int, input().split())
fact = [1] * (n + m)
for i in range(1, n + m):
    fact[i] = fact[i - 1] * i % MOD
print(fact[n + m - 1] * pow(fact[m] * fact[n - 1], MOD - 2, MOD) % MOD)
