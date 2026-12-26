"""---
titulo: El segmento más alto, en cada x
problema: https://cses.fi/problemset/task/3428
original: Line Segments Trace II
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 2d hijos1 intercambia parejas rectas tuple_list
  res: lista  # 1d crece list
entrada: |
  3 6
  0 6 3 0
  1 1 5 5
  4 3 5 1
salida: |
  6 4 2 3 4 5 -1
---"""
# Árbol de Li Chao. Un segmento se reparte en tramos del árbol, y en cada uno se queda la recta que gana
# en el medio. La que pierde solo puede ganar en una de las dos mitades: se baja con ella a esa.
def en(r, x):                               # una recta es (k, b): y = k · x + b
    return r[0] * x + r[1]


def compite(r, p, l, d):
    c = (l + d) // 2
    if en(r, c) > en(t[p], c):
        r, t[p] = t[p], r
    if l == d:
        return
    if en(r, l) > en(t[p], l):
        compite(r, 2 * p, l, c)
    if en(r, d) > en(t[p], d):
        compite(r, 2 * p + 1, c + 1, d)


def pon(r, a, b, p, l, d):
    if b < l or d < a:
        return
    if a <= l and d <= b:
        compite(r, p, l, d)
        return
    c = (l + d) // 2
    pon(r, a, b, 2 * p, l, c)
    pon(r, a, b, 2 * p + 1, c + 1, d)


n, m = map(int, input().split())
t = [(0, -1)] * (4 * (m + 1))
for _ in range(n):
    x1, y1, x2, y2 = map(int, input().split())
    k = (y2 - y1) // (x2 - x1)
    pon((k, y1 - k * x1), x1, x2, 1, 0, m)
res = []
for x in range(m + 1):
    y = -1
    p, l, d = 1, 0, m
    while True:                             # de la raíz a la hoja de x, el mejor de todos
        y = max(y, en(t[p], x))
        if l == d:
            break
        c = (l + d) // 2
        if x <= c:
            p, d = 2 * p, c
        else:
            p, l = 2 * p + 1, c + 1
    res.append(y)
print(*res)
