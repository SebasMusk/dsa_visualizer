"""---
titulo: ¿Se cortan dos segmentos?
problema: https://cses.fi/problemset/task/2190
original: Line Segment Intersection
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d geometria list seguidos
  p[]: puntos  # 2d geometria parejas tuple_list
entrada: |
  3
  1 1 5 3 1 2 4 1
  1 1 5 3 1 1 4 3
  1 1 5 3 2 3 4 4
salida: |
  YES
  YES
  NO
---"""
# Se cortan si los extremos de cada uno quedan a lados distintos del otro. Si algún producto es 0, un
# extremo está en la recta del otro, y falta ver si cae dentro.
def lado(a, b, c):
    p = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return (p > 0) - (p < 0)


def dentro(a, b, c):                        # c, que está en la recta ab, ¿cae entre a y b?
    return min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= c[1] <= max(a[1], b[1])


for _ in range(int(input())):
    v = list(map(int, input().split()))
    p = [(v[i], v[i + 1]) for i in range(0, 8, 2)]
    a, b = lado(p[0], p[1], p[2]), lado(p[0], p[1], p[3])
    c, d = lado(p[2], p[3], p[0]), lado(p[2], p[3], p[1])
    corta = a * b < 0 and c * d < 0
    if a == 0 and dentro(p[0], p[1], p[2]):
        corta = True
    if b == 0 and dentro(p[0], p[1], p[3]):
        corta = True
    if c == 0 and dentro(p[2], p[3], p[0]):
        corta = True
    if d == 0 and dentro(p[2], p[3], p[1]):
        corta = True
    print("YES" if corta else "NO")
