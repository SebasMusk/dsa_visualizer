"""---
titulo: El tramo que más suma
problema: https://cses.fi/problemset/task/1643
original: Maximum Subarray Sum
tema: dp
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  8
  -1 3 -2 5 3 -5 2 2
salida: |
  9
---"""
# La mejor suma que acaba en x: o sigue el tramo anterior, o empieza de nuevo en x.
n = int(input())
a = list(map(int, input().split()))
actual = mejor = a[0]
for x in a[1:]:
    actual = max(x, actual + x)
    mejor = max(mejor, actual)
print(mejor)
