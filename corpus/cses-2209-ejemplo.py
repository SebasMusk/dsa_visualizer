"""---
titulo: Collares distintos: Burnside
problema: https://cses.fi/problemset/task/2209
original: Counting Necklaces
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  giros: lista  # 1d cuenta list
entrada: |
  4 3
salida: |
  24
---"""
# Dos collares son el mismo si uno es el otro girado. Burnside: la media, entre los n giros, de cuántos no cambian.
# Un giro de k perlas deja igual al collar si se repite cada mcd(k, n) perlas: m^mcd(k, n).
from math import gcd

MOD = 10**9 + 7
n, m = map(int, input().split())
giros = [0] * (n + 1)                   # giros[d]: en cuántos se repite cada d perlas
for k in range(n):
    giros[gcd(k, n)] += 1
total = 0
for d in range(1, n + 1):
    if giros[d]:
        total += giros[d] * pow(m, d, MOD)
print(total * pow(n, MOD - 2, MOD) % MOD)      # dividir entre n es multiplicar por su inverso
