"""---
titulo: El área de un polígono
problema: https://cses.fi/problemset/task/2191
original: Polygon Area
tema: geometria
nivel: 1
autor: ejemplo
vistas:
  p: puntos  # 2d da_la_vuelta fija geometria parejas seguidos tuple_list
entrada: |
  5
  1 1
  5 2
  6 5
  3 4
  1 6
salida: |
  28
---"""
# La fórmula del zapato: cada lado suma el producto vectorial de sus extremos. Lo de fuera se resta solo.
n = int(input())
p = [tuple(map(int, input().split())) for _ in range(n)]
doble = 0
for i in range(n):
    x1, y1 = p[i]
    x2, y2 = p[(i + 1) % n]
    doble += x1 * y2 - x2 * y1
print(abs(doble))                       # el juez pide el doble, que siempre es entero
