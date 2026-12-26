"""---
titulo: Partir en tramos sin repetidos
problema: https://cses.fi/problemset/task/3190
original: Distinct Values Splits
tema: dp
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d list
  ultimo: mapa  # map mapa
entrada: |
  6
  3 1 3 5 1 2
salida: |
  22
---"""
# formas[i]: maneras de partir los i primeros. El último tramo puede empezar en cualquier sitio desde el
# que no haya repetidos hasta i: es una ventana, y se lleva sumada.
MOD = 10**9 + 7
n = int(input())
formas = [1] + [0] * n
ultimo = {}                                 # dónde salió cada número por última vez
desde = 1                                   # el primer sitio en el que puede empezar el tramo
ventana = 1                                 # formas[desde-1] + … + formas[i-1]
for i, x in enumerate(map(int, input().split()), 1):
    while desde <= ultimo.get(x, 0):
        ventana -= formas[desde - 1]
        desde += 1
    ultimo[x] = i
    formas[i] = ventana % MOD
    ventana += formas[i]
print(formas[n])
