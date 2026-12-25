"""---
titulo: Elevar a una potencia elevada a otra
problema: https://cses.fi/problemset/task/1712
original: Exponentiation II
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  2
  3 7 1
  15 2 2
salida: |
  2187
  50625
---"""
# a^(b^c) con módulo primo: por el pequeño teorema de Fermat, el exponente se puede tomar módulo MOD - 1.
MOD = 10 ** 9 + 7

def potencia(a, b, m):
    r = 1
    while b:
        if b % 2:
            r = r * a % m
        a = a * a % m
        b //= 2
    return r

for _ in range(int(input())):
    a, b, c = map(int, input().split())
    e = potencia(b, c, MOD - 1)
    print(potencia(a, e, MOD))
