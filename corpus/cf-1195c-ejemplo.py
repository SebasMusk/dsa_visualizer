"""---
titulo: Jugadores de dos filas, sin repetir fila
problema: https://codeforces.com/problemset/problem/1195/C
original: Basketball Exercise
tema: dp
nivel: 2
autor: ejemplo
vistas:
  h: rejilla  # 2d dos_indices fija list
  d: rejilla  # 2d dos_indices list
entrada: |
  5
  4 7 1 6 3
  5 2 8 9 1
salida: |
  27
---"""
# d[f][i]: lo más que suman los elegidos de las i primeras columnas si el último es de la fila f. O el de
# la columna i no se coge, o el anterior era de la otra fila.
n = int(input())
h = [[0] + list(map(int, input().split())) for _ in range(2)]
d = [[0] * (n + 1) for _ in range(2)]
for i in range(1, n + 1):
    for f in range(2):
        d[f][i] = max(d[f][i - 1], d[1 - f][i - 1] + h[f][i])
print(max(d[0][n], d[1][n]))
