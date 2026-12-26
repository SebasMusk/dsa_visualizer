"""---
titulo: Potencia rápida
problema: https://cses.fi/problemset/task/1095
original: Exponentiation
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  2
  3 13
  2 40
salida: |
  1594323
  511620083
---"""
# a^b mirando b en binario: se eleva al cuadrado en cada bit y se multiplica donde hay un 1. Python ya lo trae hecho: pow(a, b, MOD).
MOD = 10**9 + 7


def potencia(a, b):
    r = 1
    while b > 0:
        if b & 1:
            r = r * a % MOD
        a = a * a % MOD
        b >>= 1
    return r


for _ in range(int(input())):
    a, b = map(int, input().split())
    print(potencia(a, b))
