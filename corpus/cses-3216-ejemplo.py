"""---
titulo: Cuánto tarda la pelota en volver, y por cuántas casillas pasa
problema: https://cses.fi/problemset/task/3216
original: Bouncing Ball Cycle
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  3
  5 4
  3 3
  7 5
salida: |
  24 10
  4 3
  24 12
---"""
# Vuelve cuando la fila y la columna acaban de ir y venir a la vez: a los 2 · mcm(n - 1, m - 1) pasos. A la mitad llega a una esquina y desanda el camino; así que solo se repiten las
# casillas en las que el de ida se cruza consigo mismo.
from math import gcd

t = int(input())
for _ in range(t):
    n, m = map(int, input().split())
    a, b = n - 1, m - 1
    mitad = a * b // gcd(a, b)
    idas, vueltas = mitad // a, mitad // b
    cruces = (idas - 1) * (vueltas - 1) // 2
    print(2 * mitad, mitad + 1 - cruces)
