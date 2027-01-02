"""---
titulo: Rectas que solo valen en un tramo
problema: https://cses.fi/problemset/task/3430
original: Lines and Queries II
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  pide: cubetas  # 2d_desigual fija list no_nodos
  p: lista  # 1d list
entrada: |
  6
  1 1 0 0 7
  2 9
  1 -1 9 3 15
  2 3
  2 6
  2 9
salida: |
  NO
  6
  6
  0
---"""
# Li Chao con nodos que se crean cuando hacen falta. Cada recta se reparte entre los tramos que cubre
# enteros, y en cada uno compite por el punto medio: la que pierde baja a la mitad donde aún puede ganar.
NADA = -10**19


class Nodo:
    def __init__(self):
        self.r = (0, NADA)                  # sin recta
        self.izq = self.der = None


def en(r, x):                               # una recta es (a, b): y = a · x + b
    return r[0] * x + r[1]


def pon(t, r, a, b, l, d):
    if b < l or d < a:
        return t
    if t is None:
        t = Nodo()
    m = (l + d) // 2
    if a <= l and d <= b:
        if en(r, m) > en(t.r, m):
            r, t.r = t.r, r
        if l == d or r[1] == NADA:
            return t
        if en(r, l) > en(t.r, l):
            t.izq = pon(t.izq, r, a, b, l, m)
        if en(r, d) > en(t.r, d):
            t.der = pon(t.der, r, a, b, m + 1, d)
        return t
    t.izq = pon(t.izq, r, a, b, l, m)
    t.der = pon(t.der, r, a, b, m + 1, d)
    return t


pide = [list(map(int, input().split())) for _ in range(int(input()))]
fin = max([p[1] for p in pide if p[0] == 2], default=0)         # la x más grande por la que se pregunta
raiz = None
for que, *p in pide:
    if que == 1:
        a, b, l, d = p
        raiz = pon(raiz, (a, b), l, d, 0, fin)
        continue
    x = p[0]
    mejor = NADA
    izq, der = 0, fin
    t = raiz
    while t is not None:
        if t.r[1] != NADA:
            mejor = max(mejor, en(t.r, x))
        m = (izq + der) // 2
        if x <= m:
            t, der = t.izq, m
        else:
            t, izq = t.der, m + 1
    print("NO" if mejor == NADA else mejor)
