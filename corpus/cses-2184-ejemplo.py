"""---
titulo: La suma que no sale, por tramos
problema: https://cses.fi/problemset/task/2184
original: Missing Coin Sum Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x[]: lista  # 1d fija list
  orden: lista  # 1d fija list
  raiz: lista  # 1d crece list
entrada: |
  5 3
  2 9 1 2 7
  2 4
  4 4
  1 5
salida: |
  4
  1
  6
---"""
# Si con las monedas de hasta s se llega a todo lo menor que s + 1, se mira cuánto suman TODAS las del
# tramo que valen como mucho s + 1. Si no crece, esa es la que falta; y si crece, lo hace al doble cada
# dos veces: son pocas vueltas. Las sumas por posición y valor salen de un árbol de segmentos persistente:
# una versión por prefijo.
from bisect import bisect_right


def pon(antes, l, r, i, x):                 # una copia del camino hasta la hoja i
    p = len(suma)
    izq.append(izq[antes])
    der.append(der[antes])
    suma.append(suma[antes] + x)
    if l == r:
        return p
    m = (l + r) // 2
    if i <= m:
        izq[p] = pon(izq[antes], l, m, i, x)
    else:
        der[p] = pon(der[antes], m + 1, r, i, x)
    return p


def hasta(a, b, l, r, i):                   # lo que suman los i valores más pequeños en la versión b y no en la a
    if i < l:
        return 0
    if r <= i:
        return suma[b] - suma[a]
    m = (l + r) // 2
    return hasta(izq[a], izq[b], l, m, i) + hasta(der[a], der[b], m + 1, r, i)


n, q = map(int, input().split())
x = list(map(int, input().split()))
orden = sorted(set(x))                      # los valores, numerados de menor a mayor
N = len(orden)
izq, der, suma = [0], [0], [0]
raiz = [0]
for v in x:
    raiz.append(pon(raiz[-1], 1, N, bisect_right(orden, v), v))
for _ in range(q):
    a, b = map(int, input().split())
    s = 0
    while True:
        nueva = hasta(raiz[a - 1], raiz[b], 1, N, bisect_right(orden, s + 1))
        if nueva == s:
            break
        s = nueva
    print(s + 1)
