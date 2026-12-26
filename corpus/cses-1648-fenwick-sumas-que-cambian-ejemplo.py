"""---
titulo: Fenwick: sumas que cambian
problema: https://cses.fi/problemset/task/1648
original: Dynamic Range Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  bit: fenwick  # 1d cuenta list lowbit1
entrada: |
  8 3
  3 2 4 5 1 1 5 3
  2 1 4
  1 3 1
  2 1 8
salida: |
  14
  21
---"""
# bit[i] guarda la suma de un trozo que acaba en i y mide lo que diga su bit más bajo, i & -i. Para sumar
# hasta i se van quitando bits; para cambiar un valor se avanza por los trozos que lo contienen. Las dos
# cosas, en log n pasos.
def add(i, x):
    while i <= n:
        bit[i] += x
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


n, q = map(int, input().split())
a = [0] + list(map(int, input().split()))
bit = [0] * (n + 1)
for i in range(1, n + 1):
    add(i, a[i])
for _ in range(q):
    t, x, y = map(int, input().split())
    if t == 1:
        add(x, y - a[x])
        a[x] = y
    else:
        print(hasta(y) - hasta(x - 1))
