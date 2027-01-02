"""---
titulo: Cuadrados con todas las letras
problema: https://cses.fi/problemset/task/3415
original: All Letter Subgrid Count I
tema: dp
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  hace: rejilla  # 2d dos_indices list
  lado: rejilla  # 2d dos_indices list
entrada: |
  4 2
  AAAA
  AABA
  AAAA
  BAAA
salida: |
  10
---"""
# Para cada letra, lo que tiene que medir el cuadrado que acaba en una casilla para contenerla: 1 si es
# ella, y si no, uno más que el menor de los tres vecinos. Hace falta el mayor de todas las letras; y a
# partir de ahí, cualquiera que quepa.
n, k = map(int, input().split())
g = [input() for _ in range(n)]
hace = [[0] * n for _ in range(n)]          # el mayor de lo que piden las letras vistas
for letra in range(k):
    c = chr(ord("A") + letra)
    lado = [[10**9] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if g[i][j] == c:
                lado[i][j] = 1
            elif i > 0 and j > 0:
                lado[i][j] = 1 + min(lado[i - 1][j], lado[i][j - 1], lado[i - 1][j - 1])
            hace[i][j] = max(hace[i][j], lado[i][j])
total = 0
for i in range(n):
    for j in range(n):
        total += max(0, min(i, j) + 1 - hace[i][j] + 1)
print(total)
