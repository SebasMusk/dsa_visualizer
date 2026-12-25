"""---
titulo: La suma de todas las distancias de Manhattan
problema: https://cses.fi/problemset/task/3411
original: All Manhattan Distances
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  xs: lista  # 1d crece list
  ys: lista  # 1d crece list
entrada: |
  4
  2 1
  0 3
  5 2
  1 -1
salida: |
  29
---"""
# Las x y las y van por separado. Con las x ordenadas, a la que está en el sitio i se le restan las i de antes: suma i · x menos lo que
# suman ellas.
def separadas(v):
    total = antes = 0
    for i, x in enumerate(sorted(v)):
        total += i * x - antes
        antes += x
    return total


n = int(input())
xs, ys = [], []
for _ in range(n):
    x, y = map(int, input().split())
    xs.append(x)
    ys.append(y)
print(separadas(xs) + separadas(ys))
