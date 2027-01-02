"""---
titulo: Partir una lista para que los cuadrados sumen poco
problema: https://cses.fi/problemset/task/2086
original: Subarray Squares
tema: dp
nivel: 3
autor: ejemplo
vistas:
  p: lista  # 1d crece list
  dp: lista  # 1d list no_enteros
  sig: lista  # 1d list no_enteros
  cola: rectas  # 2d crece deque mengua parejas rectas
entrada: |
  6 3
  4 1 3 2 5 1
salida: |
  86
---"""
# (p[i] - p[j])² = p[i]² - 2·p[j]·p[i] + p[j]²: para cada corte j, una recta en p[i]. Hace falta la más
# baja en cada punto; como las pendientes bajan y los puntos avanzan, las que quedan atrás no vuelven a
# servir y basta con una cola.
from collections import deque


def en(recta, x):
    k, b = recta
    return k * x + b


def sobra(v, u, r):                         # ¿la del medio ya no hace falta entre las otras dos?
    return (r[1] - v[1]) * (v[0] - u[0]) <= (u[1] - v[1]) * (v[0] - r[0])


INF = 10**18
n, trozos = map(int, input().split())
p = [0]
for x in map(int, input().split()):
    p.append(p[-1] + x)
dp = [0] + [INF] * n
for _ in range(trozos):
    sig = [INF] * (n + 1)
    cola = deque()
    for i in range(1, n + 1):
        if dp[i - 1] < INF:
            r = (-2 * p[i - 1], dp[i - 1] + p[i - 1] ** 2)
            while len(cola) > 1 and sobra(cola[-2], cola[-1], r):
                cola.pop()
            cola.append(r)
        while len(cola) > 1 and en(cola[1], p[i]) <= en(cola[0], p[i]):
            cola.popleft()
        if cola:
            sig[i] = en(cola[0], p[i]) + p[i] ** 2
    dp = sig
print(dp[n])
