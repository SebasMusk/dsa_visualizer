"""---
titulo: Quedarse con un número y perder sus vecinos
problema: https://codeforces.com/problemset/problem/455/A
original: Boredom
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  cuantos: lista  # 1d cuenta list
  mejor: lista  # 1d list
entrada: |
  9
  1 2 1 3 2 2 2 2 5
salida: |
  15
---"""
# Quedarse con los x da x puntos por cada uno, pero prohíbe los x - 1: o se cogen los x, o se deja todo como estaba.
n = int(input())
a = list(map(int, input().split()))
tope = max(a)
cuantos = [0] * (tope + 1)
for x in a:
    cuantos[x] += 1
mejor = [0] * (tope + 1)
mejor[1] = cuantos[1]
for x in range(2, tope + 1):
    mejor[x] = max(mejor[x - 1], mejor[x - 2] + x * cuantos[x])
print(mejor[tope])
