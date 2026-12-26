"""---
titulo: Sumas de tramos con un Fenwick
problema: https://cses.fi/problemset/task/1646
original: Static Range Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  arr: lista  # 1d fija list
  ft.tree: fenwick  # clase:Fenwick 1d cuenta list lowbit1
entrada: |
  8 2
  3 2 4 5 1 1 5 3
  2 4
  5 8
salida: |
  11
  10
---"""
# tree[i] guarda la suma de un trozo que acaba en i y mide lo que diga su bit más bajo, i & -i. Para sumar hasta i se van quitando bits; para cambiar un valor se avanza por
# los trozos que lo contienen.
class Fenwick:
    def __init__(self, n):
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i, x):
        while i <= self.n:
            self.tree[i] += x
            i += i & (-i)

    def sum(self, i):
        s = 0
        while i > 0:
            s += self.tree[i]
            i -= i & (-i)
        return s


n, q = map(int, input().split())
arr = list(map(int, input().split()))
ft = Fenwick(n)
for i, x in enumerate(arr, 1):
    ft.add(i, x)
for _ in range(q):
    a, b = map(int, input().split())
    print(ft.sum(b) - ft.sum(a - 1))
