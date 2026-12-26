"""---
titulo: ¿Está dentro del polígono?
problema: https://cses.fi/problemset/task/2192
original: Point in Polygon
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  p: puntos  # 2d da_la_vuelta fija geometria parejas seguidos tuple_list
entrada: |
  5 3
  1 1
  6 2
  7 6
  4 3
  2 7
  3 3
  5 5
  1 4
salida: |
  INSIDE
  OUTSIDE
  OUTSIDE
---"""
# Se lanza un rayo hacia la derecha y se cuentan los lados que corta: impar, dentro; par, fuera.
def cruz(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def mira(q):
    cortes = 0
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        if a[1] > b[1]:                     # a, el de abajo
            a, b = b, a
        c = cruz(a, b, q)
        if c == 0 and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and a[1] <= q[1] <= b[1]:
            return "BOUNDARY"
        if a[1] <= q[1] < b[1] and c > 0:
            cortes += 1
    return "INSIDE" if cortes % 2 == 1 else "OUTSIDE"


n, m = map(int, input().split())
p = [tuple(map(int, input().split())) for _ in range(n)]
for _ in range(m):
    q = tuple(map(int, input().split()))
    print(mira(q))
