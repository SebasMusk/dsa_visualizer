"""---
titulo: Cuántos cruces hay: línea de barrido
problema: https://cses.fi/problemset/task/1740
original: Intersection Points
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  sucesos: lista  # 2d crece ordena tuple_list
  ys: lista  # 1d crece list ordena
  bit: fenwick  # 1d cuenta list lowbit1
entrada: |
  4
  1 3 8 3
  2 6 9 6
  4 1 4 8
  7 5 7 9
salida: |
  3
---"""
# Una línea vertical avanza por las x. Los segmentos horizontales se encienden y se apagan en un Fenwick,
# en su y; al llegar a uno vertical se pregunta cuántos hay encendidos entre sus extremos. De las y solo
# importa el orden: se numeran.
from bisect import bisect_right


def suma(i, v):
    while i < len(bit):
        bit[i] += v
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


def numero(y):                              # cuántas no pasan de y
    return bisect_right(ys, y)


sucesos = []                                # (x, tipo, y1, y2)
ys = []                                     # las de los horizontales
for _ in range(int(input())):
    x1, y1, x2, y2 = map(int, input().split())
    if y1 == y2:
        sucesos.append((x1, 0, y1, 0))      # se enciende
        sucesos.append((x2, 2, y1, 0))      # se apaga
        ys.append(y1)
    else:
        sucesos.append((x1, 1, y1, y2))     # pregunta
sucesos.sort()
ys.sort()
bit = [0] * (len(ys) + 1)
cruces = 0
for x, tipo, a, b in sucesos:
    if tipo == 0:
        suma(numero(a), 1)
    elif tipo == 2:
        suma(numero(a), -1)
    else:
        cruces += hasta(numero(b)) - hasta(numero(a - 1))
print(cruces)
