"""---
titulo: Collares distintos: Burnside
problema: https://cses.fi/problemset/task/2209
original: Counting Necklaces
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
entrada: |
  4 3
salida: |
  24
---"""
# Dos collares son el mismo si uno es el otro girado. Burnside: la media, entre los n giros, de cuántos no cambian.
# Un giro de k perlas deja igual al collar si se repite cada mcd(k, n) perlas: m^mcd(k, n).
from math import gcd
n, m = map(int, input().split())
total = 0
for k in range(n):
    ciclos = gcd(k, n)
    total += m ** ciclos
print(total // n % (10 ** 9 + 7))
