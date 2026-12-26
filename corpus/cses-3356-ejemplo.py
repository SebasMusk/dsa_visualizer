"""---
titulo: ¿Son todos distintos? Con cambios
problema: https://cses.fi/problemset/task/3356
original: Distinct Values Queries II
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  st: segmentos  # 1d hijos1 list
  x: lista  # 1d list
  donde: mapa  # grupos map mapa_listas
  s: lista  # 1d crece list mengua
entrada: |
  5 4
  3 2 7 2 8
  2 1 4
  1 2 3
  2 2 5
  2 1 3
salida: |
  NO
  YES
  NO
---"""
# Para cada posición, dónde sale otra vez su valor. En [a, b] no se repite nada si la próxima vez más
# cercana de todas las del tramo cae detrás de b: es un mínimo. Un cambio solo toca a la posición y a la
# anterior de cada valor.
from bisect import bisect_left


def pon(i, prox):
    p = i + N
    st[p] = prox
    p //= 2
    while p >= 1:
        st[p] = min(st[2 * p], st[2 * p + 1])
        p //= 2


def quita(i):
    s = donde[x[i]]
    k = bisect_left(s, i)
    s.pop(k)
    if k > 0:
        pon(s[k - 1], s[k] if k < len(s) else n + 1)


def mete(i, v):
    x[i] = v
    s = donde.setdefault(v, [])
    k = bisect_left(s, i)
    s.insert(k, i)
    pon(i, s[k + 1] if k + 1 < len(s) else n + 1)
    if k > 0:
        pon(s[k - 1], i)


n, q = map(int, input().split())
N = 1
while N < n + 1:
    N *= 2
st = [n + 1] * (2 * N)
x = [0] * (n + 1)
donde = {}                                  # en qué posiciones está cada valor, en orden
for i, v in enumerate(map(int, input().split()), 1):
    mete(i, v)
for _ in range(q):
    que, a, b = map(int, input().split())
    if que == 1:
        quita(a)
        mete(a, b)
        continue
    cerca = n + 1
    l, r = a + N, b + N + 1
    while l < r:
        if l % 2 == 1:
            cerca = min(cerca, st[l])
            l += 1
        if r % 2 == 1:
            r -= 1
            cerca = min(cerca, st[r])
        l //= 2
        r //= 2
    print("YES" if cerca > b else "NO")
