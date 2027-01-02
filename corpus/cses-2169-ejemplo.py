"""---
titulo: Cuántos intervalos tiene dentro cada uno
problema: https://cses.fi/problemset/task/2169
original: Nested Ranges Count
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  v: lista  # 2d crece ordena tuple_list
  fines: lista  # 1d fija list
  contiene: lista  # 1d list
  dentro: lista  # 1d list
  bit: fenwick  # 1d cuenta list lowbit1
entrada: |
  5
  1 6
  2 4
  4 8
  3 6
  7 9
salida: |
  2 0 0 0 0
  0 1 0 1 0
---"""
# Ordenados por dónde empiezan (y si empatan, primero el largo), dentro de uno solo puede haber de los que
# van detrás: los que acaban antes o a la vez. Se cuentan con un Fenwick sobre los finales. De ellos solo
# importa el orden: se numeran.
from bisect import bisect_left


def suma(i):
    while i <= n:
        bit[i] += 1
        i += i & -i


def cuantos(i):                             # cuántos hay en 1..i
    total = 0
    while i > 0:
        total += bit[i]
        i -= i & -i
    return total


n = int(input())
v = []
for i in range(n):
    l, r = map(int, input().split())
    v.append((l, r, i))
fines = sorted(r for l, r, i in v)
v = [(l, bisect_left(fines, r) + 1, i) for l, r, i in v]
v.sort(key=lambda t: (t[0], -t[1]))
contiene, dentro = [0] * n, [0] * n
bit = [0] * (n + 1)
for l, r, i in reversed(v):
    contiene[i] = cuantos(r)
    suma(r)
bit = [0] * (n + 1)
for k in range(n):
    l, r, i = v[k]
    dentro[i] = k - cuantos(r - 1)          # los de antes, menos los que acaban antes que él
    suma(r)
print(*contiene)
print(*dentro)
