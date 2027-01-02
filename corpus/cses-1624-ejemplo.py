"""---
titulo: Cuatro reinas: vuelta atrás
problema: https://cses.fi/problemset/task/1624
original: Chessboard and Queens
tema: completa
nivel: 2
autor: ejemplo
vistas:
  tablero: rejilla  # 2d dos_indices list
  col: lista  # 1d list no_enteros
  d1: lista  # 1d list no_enteros
  d2: lista  # 1d list no_enteros
entrada: |
  ....
  ....
  ...*
  ....
salida: |
  1
---"""
# Una reina por fila. En cada una se prueban las columnas que no ataca ninguna de antes; al volver, se
# quita y se prueba la siguiente. Dos casillas están en la misma diagonal si f + c, o f - c, vale lo
# mismo.
import sys


def pon(f):
    global soluciones
    if f == n:
        soluciones += 1
        return
    for c in range(n):
        if tablero[f][c] == "*" or col[c] or d1[f + c] or d2[f - c + n]:
            continue
        col[c] = d1[f + c] = d2[f - c + n] = True
        tablero[f][c] = "Q"
        pon(f + 1)
        tablero[f][c] = "."
        col[c] = d1[f + c] = d2[f - c + n] = False


tablero = [list(fila) for fila in sys.stdin.read().split()]       # en el juez es siempre de 8 × 8
n = len(tablero)
col, d1, d2 = [False] * n, [False] * 2 * n, [False] * 2 * n
soluciones = 0
pon(0)
print(soluciones)
