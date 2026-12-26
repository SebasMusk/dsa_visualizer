"""---
titulo: El prefijo que más suma
problema: https://cses.fi/problemset/task/2166
original: Prefix Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  st: segmentos  # 2d hijos1 parejas tuple_list
entrada: |
  6 3
  2 -1 4 -9 5 3
  2 1 6
  1 4 -2
  2 2 6
salida: |
  5
  9
---"""
# Cada nodo guarda la suma de su tramo y la mejor suma empezando por su izquierda. Al juntar dos, el mejor
# comienzo o se queda en el izquierdo, o lo coge entero y sigue por el derecho.
def junta(a, b):
    return a[0] + b[0], max(a[1], a[0] + b[1])


def pon(p, l, r, i, x):
    if l == r:
        st[p] = (x, max(0, x))
        return
    m = (l + r) // 2
    if i <= m:
        pon(2 * p, l, m, i, x)
    else:
        pon(2 * p + 1, m + 1, r, i, x)
    st[p] = junta(st[2 * p], st[2 * p + 1])


def pide(p, l, r, a, b):
    if b < l or r < a:
        return 0, 0
    if a <= l and r <= b:
        return st[p]
    m = (l + r) // 2
    return junta(pide(2 * p, l, m, a, b), pide(2 * p + 1, m + 1, r, a, b))


n, q = map(int, input().split())
st = [(0, 0)] * (4 * n)                     # (suma, mejor comienzo)
for i, x in enumerate(map(int, input().split()), 1):
    pon(1, 1, n, i, x)
for _ in range(q):
    que, a, b = map(int, input().split())
    if que == 1:
        pon(1, 1, n, a, b)
    else:
        print(pide(1, 1, n, a, b)[1])
