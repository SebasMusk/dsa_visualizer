"""---
titulo: En cuántas tiendas me llega el dinero
problema: https://codeforces.com/problemset/problem/706/B
original: Interesting drink
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  precio: lista  # 1d fija list
entrada: |
  6
  7 3 10 6 11 3
  4
  10
  2
  3
  20
salida: |
  5
  0
  2
  6
---"""
# Con los precios ordenados, los que se pueden pagar están todos al principio: bisect_right dice dónde acaban.
from bisect import bisect_right

n = int(input())
precio = sorted(map(int, input().split()))
for _ in range(int(input())):
    dinero = int(input())
    print(bisect_right(precio, dinero))
