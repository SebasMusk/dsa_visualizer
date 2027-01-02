"""---
titulo: El cartel más grande que cabe en cada trozo de valla
problema: https://cses.fi/problemset/task/3227
original: Sliding Window Advertisement
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  h: lista  # 1d fija list
  izq: lista  # 1d list
  der: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  t: segmentos  # 2d hijos1 intercambia parejas rectas tuple_list
entrada: |
  5 3
  2 4 3 1 5
salida: |
  6 6 5
---"""
# Cada tabla da un rectángulo con su altura, que llega hasta donde haya una más baja. La ventana que
# empieza en x corta de él h · (lo que se solapan): una recta que sube, un trozo llano y otra que baja. La
# mejor en cada x la dice un árbol de Li Chao.
def en(recta, x):
    k, b = recta
    return k * x + b


def pon(r, a, b, p, l, d):                  # la recta r, solo entre a y b
    if b < l or d < a or b < a:
        return
    c = (l + d) // 2
    if a <= l and d <= b:
        if en(r, c) > en(t[p], c):
            r, t[p] = t[p], r
        if l == d:
            return
        if en(r, l) > en(t[p], l):
            pon(r, a, b, 2 * p, l, c)
        if en(r, d) > en(t[p], d):
            pon(r, a, b, 2 * p + 1, c + 1, d)
        return
    pon(r, a, b, 2 * p, l, c)
    pon(r, a, b, 2 * p + 1, c + 1, d)


def mayor(x):
    p, l, d = 1, 0, m
    mejor = en(t[p], x)
    while l < d:
        c = (l + d) // 2
        if x <= c:
            p = 2 * p
            d = c
        else:
            p = 2 * p + 1
            l = c + 1
        mejor = max(mejor, en(t[p], x))
    return mejor


n, k = map(int, input().split())
m = n - k                                   # la última x donde cabe una ventana
h = list(map(int, input().split()))
izq, der = [0] * n, [n - 1] * n             # hasta dónde llega el rectángulo de cada una
pila = []
for i in range(n):
    while pila and h[pila[-1]] >= h[i]:
        der[pila.pop()] = i - 1
    if pila:
        izq[i] = pila[-1] + 1
    pila.append(i)
t = [(0, 0)] * (4 * (m + 1))
for i in range(n):
    l, d = izq[i], der[i]
    ancho = min(k, d - l + 1)
    pon((h[i], h[i] * (k - l)), l - k + 1, l - k + ancho, 1, 0, m)          # entra por la derecha
    pon((0, h[i] * ancho), l - k + ancho, d + 1 - ancho, 1, 0, m)
    pon((-h[i], h[i] * (d + 1)), d + 1 - ancho, d, 1, 0, m)                 # sale por la izquierda
for x in range(m + 1):
    print(mayor(x), end=" ")
print()
