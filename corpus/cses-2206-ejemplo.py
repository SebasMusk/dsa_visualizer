"""---
titulo: La pizza más barata, contando el viaje
problema: https://cses.fi/problemset/task/2206
original: Pizzeria Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  izq: segmentos  # 1d hijos1 list
  der: segmentos  # 1d hijos1 list
  x: lista  # 1d list
entrada: |
  6 3
  8 6 4 5 7 5
  2 2
  1 5 1
  2 2
salida: |
  5
  4
---"""
# Desde la casa k, una pizzería a la izquierda cuesta precio + k - i: el mejor i es el que tiene menor
# precio - i. Y a la derecha, el de menor precio + i. Son dos árboles de mínimos, y la casa se suma o se
# resta al final.
def pon(i, precio):
    p = i + N
    izq[p] = precio - i
    der[p] = precio + i
    p //= 2
    while p >= 1:
        izq[p] = min(izq[2 * p], izq[2 * p + 1])
        der[p] = min(der[2 * p], der[2 * p + 1])
        p //= 2


def menor(t, l, r):                         # en [l, r]
    res = 10**9
    l += N
    r += N + 1
    while l < r:
        if l % 2 == 1:
            res = min(res, t[l])
            l += 1
        if r % 2 == 1:
            r -= 1
            res = min(res, t[r])
        l //= 2
        r //= 2
    return res


n, q = map(int, input().split())
N = 1
while N < n + 1:
    N *= 2
izq, der = [10**9] * (2 * N), [10**9] * (2 * N)
for i, precio in enumerate(map(int, input().split()), 1):
    pon(i, precio)
for _ in range(q):
    que, k, *x = map(int, input().split())
    if que == 1:
        pon(k, x[0])
    else:
        print(min(menor(izq, 1, k) + k, menor(der, k, n) - k))
