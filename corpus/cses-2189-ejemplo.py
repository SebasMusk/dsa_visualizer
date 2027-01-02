"""---
titulo: A qué lado de una recta: producto vectorial
problema: https://cses.fi/problemset/task/2189
original: Point Location Test
tema: geometria
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d geometria list
  p: puntos  # 2d geometria parejas tuple_list
entrada: |
  3
  1 1 5 3 2 3
  1 1 5 3 4 1
  1 1 5 3 3 2
salida: |
  LEFT
  RIGHT
  TOUCH
---"""
# (b - a) × (c - a) es positivo si c queda a la izquierda al ir de a a b, negativo si a la derecha, y 0 si
# están en línea.
def cruz(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


for _ in range(int(input())):
    v = list(map(int, input().split()))
    p = [(v[0], v[1]), (v[2], v[3]), (v[4], v[5])]
    c = cruz(p[0], p[1], p[2])
    if c > 0:
        print("LEFT")
    elif c < 0:
        print("RIGHT")
    else:
        print("TOUCH")
