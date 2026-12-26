"""---
titulo: Que suba hasta la cima y luego baje
problema: https://cses.fi/problemset/task/1747
original: Pyramid Array
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  x: lista  # 2d crece ordena parejas tuple_list
entrada: |
  6
  5 2 9 1 7 4
salida: |
  3
---"""
# De menor a mayor: cada número acaba en una de las dos puntas, y para llegar tiene que saltar a los
# mayores que haya en ese lado. Se lleva a la que menos cueste. Los que quedan por colocar se cuentan con
# un árbol de Fenwick.
def suma(i, d):
    while i <= n:
        bit[i] += d
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


n = int(input())
bit = [0] * (n + 1)
x = []                                      # (valor, sitio)
for i, v in enumerate(map(int, input().split()), 1):
    x.append((v, i))
    suma(i, 1)
x.sort()
total, quedan = 0, n
for v, i in x:
    suma(i, -1)
    quedan -= 1
    izq = hasta(i)
    der = quedan - izq
    total += min(izq, der)
print(total)
