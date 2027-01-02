"""---
titulo: El bosque que cambia: Fenwick en dos dimensiones
problema: https://cses.fi/problemset/task/1739
original: Forest Queries II
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  s: rejilla  # 2d cuenta dos_indices list lowbit1
  bosque: rejilla  # 2d dos_indices list
  otra: lista  # 1d list
entrada: |
  4 3
  .*..
  *.**
  **..
  ...*
  2 1 1 3 3
  1 2 2
  2 1 1 3 3
salida: |
  5
  6
---"""
# Un Fenwick en el que cada casilla es otro Fenwick: para sumar y para preguntar se salta en filas y en
# columnas.
def suma(y, x, v):
    i = y
    while i <= n:
        j = x
        while j <= n:
            s[i][j] += v
            j += j & -j
        i += i & -i


def hasta(y, x):
    total = 0
    i = y
    while i > 0:
        j = x
        while j > 0:
            total += s[i][j]
            j -= j & -j
        i -= i & -i
    return total


n, q = map(int, input().split())
s = [[0] * (n + 1) for _ in range(n + 1)]
bosque = [list(input()) for _ in range(n)]
for i in range(n):
    for j in range(n):
        if bosque[i][j] == "*":
            suma(i + 1, j + 1, 1)
for _ in range(q):
    que, y, x, *otra = map(int, input().split())
    if que == 1:
        if bosque[y - 1][x - 1] == "*":
            bosque[y - 1][x - 1] = "."
            suma(y, x, -1)
        else:
            bosque[y - 1][x - 1] = "*"
            suma(y, x, 1)
    else:
        y2, x2 = otra
        print(hasta(y2, x2) - hasta(y - 1, x2) - hasta(y2, x - 1) + hasta(y - 1, x - 1))
