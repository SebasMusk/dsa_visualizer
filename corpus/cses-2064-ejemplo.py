"""---
titulo: Cuántos paréntesis correctos: Catalan
problema: https://cses.fi/problemset/task/2064
original: Bracket Sequences I
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  fact: lista  # 1d list seguidos
entrada: |
  10
salida: |
  42
---"""
# De todas las maneras de colocar m «(» y m «)», vale una de cada m + 1: los números de Catalan, (2m)! / (m! · (m + 1)!).
# Dividir con módulo es multiplicar por el inverso, que sale con una potencia.
MOD = 10 ** 9 + 7
n = int(input())
fact = [1] * (n + 2)
for i in range(2, n + 2):
    fact[i] = fact[i - 1] * i % MOD
m = n // 2
if n % 2:
    print(0)
else:
    print(fact[n] * pow(fact[m] * fact[m + 1], MOD - 2, MOD) % MOD)
