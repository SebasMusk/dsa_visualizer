"""---
titulo: Sueldos en un rango: comprimir coordenadas
problema: https://cses.fi/problemset/task/1144
original: Salary Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  sueldo: lista  # 1d list
  valores: lista  # 1d crece set
  ordenes: lista  # 2d crece tuple_list
  gente.s: fenwick  # clase:Fenwick 1d cuenta list lowbit1
entrada: |
  5 4
  30 70 20 20 50
  ? 20 30
  ! 3 90
  ? 20 30
  ? 50 90
salida: |
  3
  2
  3
---"""
# Los sueldos llegan a mil millones, pero solo importan los que salen: se ordenan, y cada uno pasa a ser
# su puesto. Con números tan pequeños, un Fenwick cuenta cuánta gente hay hasta cada puesto.
from bisect import bisect_right


class Fenwick:
    def __init__(self, n):
        self.s = [0] * (n + 1)

    def suma(self, i, x):
        while i < len(self.s):
            self.s[i] += x
            i += i & -i

    def hasta(self, i):
        total = 0
        while i > 0:
            total += self.s[i]
            i -= i & -i
        return total


def puesto(x):                              # cuántos valores hay que no pasen de x
    return bisect_right(valores, x)


n, q = map(int, input().split())
sueldo = [0] + list(map(int, input().split()))
valores = set(sueldo[1:])
ordenes = []
for _ in range(q):
    que, a, b = input().split()
    ordenes.append((que, int(a), int(b)))
    if que == "!":
        valores.add(int(b))
valores = sorted(valores)
gente = Fenwick(len(valores))
for i in range(1, n + 1):
    gente.suma(puesto(sueldo[i]), 1)
for que, a, b in ordenes:
    if que == "!":
        gente.suma(puesto(sueldo[a]), -1)
        sueldo[a] = b
        gente.suma(puesto(b), 1)
    else:
        print(gente.hasta(puesto(b)) - gente.hasta(puesto(a - 1)))
