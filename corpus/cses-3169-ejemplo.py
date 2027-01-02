"""---
titulo: Listas en las que cada dos seguidos tienen el mismo mínimo común múltiplo
problema: https://cses.fi/problemset/task/3169
original: Counting LCM Arrays
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  res[]: rejilla  # 2d dos_indices list parejas
  paso: rejilla  # 2d dos_indices list parejas
  c: rejilla  # 2d dos_indices list parejas
entrada: |
  2
  5 12
  9 7
salida: |
  559
  89
---"""
# Cada primo de k va por su cuenta. Si está elevado a e, de cada dos vecinos uno lleva la potencia entera:
# o el último la lleva, o lleva una de las e más pequeñas y el anterior sí la lleva. Queda f(n) = f(n-1) +
# e·f(n-2), y con potencias de matrices se llega a n en pocos pasos.
MOD = 10**9 + 7


def por(a, b):
    c = [[0, 0], [0, 0]]
    for i in range(2):
        for j in range(2):
            for k in range(2):
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD
    return c


def listas(n, e):
    res, paso = [[1, 0], [0, 1]], [[1, e], [1, 0]]
    n -= 1
    while n > 0:
        if n % 2 == 1:
            res = por(res, paso)
        paso = por(paso, paso)
        n //= 2
    return (res[0][0] * (e + 1) + res[0][1]) % MOD      # f(1) = e + 1, f(0) = 1


for _ in range(int(input())):
    n, k = map(int, input().split())
    res = 1
    p = 2
    while p * p <= k:
        e = 0
        while k % p == 0:
            k //= p
            e += 1
        if e > 0:
            res = res * listas(n, e) % MOD
        p += 1
    if k > 1:
        res = res * listas(n, 1) % MOD
    print(res)
