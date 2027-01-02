"""---
titulo: Ventana que se desliza: el or
problema: https://cses.fi/problemset/task/3405
original: Sliding Window Or
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d crece list
  desde: lista  # 1d list
  hasta: lista  # 1d list seguidos
entrada: |
  8 3
  5 3 4 17
salida: |
  29
---"""
# Un or no se puede deshacer. Se parte la lista en bloques de k: una ventana es el final de un bloque y el
# principio del siguiente. Con lo que se lleva desde el principio de cada bloque, y lo que queda hasta su
# final, sale cualquiera.
n, k = map(int, input().split())
x, a, b, c = map(int, input().split())
v = []
for i in range(n):
    v.append(x)
    x = (a * x + b) % c
desde, hasta = v[:], v[:]
for i in range(n):
    if i % k != 0:
        desde[i] |= desde[i - 1]
for i in range(n - 2, -1, -1):
    if (i + 1) % k != 0:
        hasta[i] |= hasta[i + 1]
res = 0
for i in range(n - k + 1):
    res ^= hasta[i] | desde[i + k - 1]
print(res)
