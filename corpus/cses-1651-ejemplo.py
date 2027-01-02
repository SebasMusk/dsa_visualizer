"""---
titulo: Sumar a un rango, preguntar por uno
problema: https://cses.fi/problemset/task/1651
original: Range Update Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  bit: fenwick  # 1d cuenta list lowbit1
  orden: lista  # 1d list
entrada: |
  8 4
  3 2 4 5 1 1 5 3
  2 4
  1 2 5 1
  2 4
  2 7
salida: |
  5
  6
  5
---"""
# Un Fenwick con las diferencias: sumar u a [a, b] es +u en a y -u en b + 1, y el valor de k es la suma
# hasta k.
def suma(i, u):
    while i <= n:
        bit[i] += u
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


n, q = map(int, input().split())
x = list(map(int, input().split()))
bit = [0] * (n + 1)
for _ in range(q):
    tipo, *orden = map(int, input().split())
    if tipo == 1:
        a, b, u = orden
        suma(a, u)
        suma(b + 1, -u)
    else:
        k = orden[0]
        print(x[k - 1] + hasta(k))
