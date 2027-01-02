"""---
titulo: Tramos divisibles entre n
problema: https://cses.fi/problemset/task/1662
original: Subarray Divisibility
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  veces: lista  # 1d cuenta list
entrada: |
  5
  3 1 2 7 4
salida: |
  1
---"""
# Un tramo es divisible si empieza y acaba en sumas con el mismo resto.
n = int(input())
a = list(map(int, input().split()))
veces = [0] * n
veces[0] = 1
resto = total = 0
for x in a:
    resto = (resto + x) % n
    total += veces[resto]
    veces[resto] += 1
print(total)
