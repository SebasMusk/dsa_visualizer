"""---
titulo: Sumas de números triangulares
problema: https://cses.fi/problemset/task/3406
original: Triangle Number Sums
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  4
  6
  7
  8
  20
salida: |
  1
  2
  3
  2
---"""
# Gauss demostró que con tres siempre basta. Así que solo hay que mirar si basta con uno, o con dos; y para saber si un número es
# triangular se mira si 8·n + 1 es un cuadrado.
from math import isqrt


def triangular(n):
    raiz = isqrt(8 * n + 1)
    return raiz * raiz == 8 * n + 1


def cuantos(n):
    if triangular(n):
        return 1
    k = 1
    while k * (k + 1) // 2 < n:
        if triangular(n - k * (k + 1) // 2):
            return 2
        k += 1
    return 3


t = int(input())
for _ in range(t):
    print(cuantos(int(input())))
