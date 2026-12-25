"""---
titulo: Dos jarras: ¿se pueden medir x litros?
problema: https://cses.fi/problemset/task/3214
original: Water Containers Queries
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  8 6 4
  8 6 5
  3 7 1
  4 9 6
salida: |
  YES
  NO
  YES
  NO
---"""
# Con dos jarras de a y b litros, llenando, vaciando y pasando de una a otra, sale cualquier múltiplo de su máximo común divisor, y nada más. Y tiene que caber.
from math import gcd

n = int(input())
for _ in range(n):
    a, b, x = map(int, input().split())
    if x <= a and x % gcd(a, b) == 0:
        print("YES")
    else:
        print("NO")
