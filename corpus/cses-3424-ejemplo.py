"""---
titulo: Filas y columnas que suman todas distinto
problema: https://cses.fi/problemset/task/3424
original: Distinct Sums Grid
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # 2d dos_indices entre_si intercambia list
  fila: lista  # 1d cuenta list
  col: lista  # 1d cuenta list
  veces: mapa  # map mapa
entrada: |
  4
salida: |
  2 1 1 3
  3 4 2 4
  1 3 2 3
  2 4 1 4
---"""
# Se llena por diagonales, de los más pequeños a los más grandes: así ya casi no se repite ninguna suma.
# Las que se repitan se arreglan cambiando dos casillas al azar; si con el cambio se repiten más, se
# deshace.
import random


def cambia(suma, i, cuanto):
    global repetidas
    if veces[suma[i]] > 1:
        repetidas -= 1
    veces[suma[i]] -= 1
    suma[i] += cuanto
    veces[suma[i]] = veces.get(suma[i], 0) + 1
    if veces[suma[i]] > 1:
        repetidas += 1


def intercambia(a, b, c, d):
    dif = g[c][d] - g[a][b]
    g[a][b], g[c][d] = g[c][d], g[a][b]
    cambia(fila, a, dif)
    cambia(fila, c, -dif)
    cambia(col, b, dif)
    cambia(col, d, -dif)


random.seed(7)
n = int(input())
g = [[0] * n for _ in range(n)]
if n < 4:
    print("IMPOSSIBLE")
else:
    k = 0
    for d in range(2 * n - 1):
        for i in range(max(0, d - n + 1), min(d, n - 1) + 1):
            g[i][d - i] = k // n + 1
            k += 1
    fila = [sum(f) for f in g]              # lo que suma cada una
    col = [sum(c) for c in zip(*g)]
    veces = {}                              # suma → cuántas filas y columnas la tienen
    for s in fila + col:
        veces[s] = veces.get(s, 0) + 1
    repetidas = 2 * n - len(veces)
    while repetidas > 0:
        a, b, c, d = [random.randrange(n) for _ in range(4)]
        antes = repetidas
        intercambia(a, b, c, d)
        if repetidas > antes:
            intercambia(a, b, c, d)         # ha ido a peor: se deshace
    for f in g:
        print(*f)
