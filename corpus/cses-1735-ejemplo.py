"""---
titulo: Árbol de segmentos perezoso
problema: https://cses.fi/problemset/task/1735
original: Range Updates and Sums
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 1d cuenta hijos1 list
  sumar: lista  # 1d cuenta list
  poner: lista  # 1d cuenta list
  x[]: lista  # 1d list
entrada: |
  4 4
  2 3 1 5
  1 1 4 2
  3 2 3
  2 1 2 7
  3 2 4
salida: |
  8
  17
---"""
# Un cambio que cubre un nodo entero se apunta ahí y no baja hasta que haga falta: poner[v] y sumar[v] son lo pendiente.
def aplica(v, l, r, tipo, x):
    if tipo == 1:
        t[v] += x * (r - l)
        if poner[v]:
            poner[v] += x
        else:
            sumar[v] += x
    else:
        t[v] = x * (r - l)
        poner[v] = x
        sumar[v] = 0


def baja(v, l, r):
    m = (l + r) // 2
    for h, a, b in ((2 * v, l, m), (2 * v + 1, m, r)):
        if poner[v]:
            aplica(h, a, b, 2, poner[v])
        if sumar[v]:
            aplica(h, a, b, 1, sumar[v])
    poner[v] = sumar[v] = 0


def cambia(v, l, r, a, b, tipo, x):
    if b <= l or r <= a:
        return
    if a <= l and r <= b:
        aplica(v, l, r, tipo, x)
        return
    baja(v, l, r)
    m = (l + r) // 2
    cambia(2 * v, l, m, a, b, tipo, x)
    cambia(2 * v + 1, m, r, a, b, tipo, x)
    t[v] = t[2 * v] + t[2 * v + 1]


def suma(v, l, r, a, b):
    if b <= l or r <= a:
        return 0
    if a <= l and r <= b:
        return t[v]
    baja(v, l, r)
    m = (l + r) // 2
    return suma(2 * v, l, m, a, b) + suma(2 * v + 1, m, r, a, b)


n, q = map(int, input().split())
t, sumar, poner = [0] * (4 * n), [0] * (4 * n), [0] * (4 * n)       # poner = 0: nada pendiente
for i, x in enumerate(map(int, input().split())):
    cambia(1, 0, n, i, i + 1, 2, x)
for _ in range(q):
    tipo, a, b, *x = map(int, input().split())
    if tipo == 3:
        print(suma(1, 0, n, a - 1, b))
    else:
        cambia(1, 0, n, a - 1, b, tipo, x[0])
