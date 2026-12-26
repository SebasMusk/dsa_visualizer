"""---
titulo: Rectángulos de una sola letra
problema: https://cses.fi/problemset/task/3414
original: Filled Subgrid Count II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  alto: lista  # 1d list
  cuantos: lista  # 1d cuenta list
  acaban: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  4 2
  AABB
  AAAB
  AAAB
  BAAA
salida: |
  40
  9
---"""
# Fila a fila, cuánto sube la misma letra en cada columna. Los rectángulos que acaban en una casilla son
# los que acababan en la última columna más baja, alargados, más los que tienen justo su altura. Esa
# columna más baja la dice una pila.
n, k = map(int, input().split())
g = [input() for _ in range(n)]
alto = [0] * n
cuantos = [0] * k
for i in range(n):
    pila = []                               # columnas de este trozo de fila, cada vez más altas
    acaban = [0] * n
    empieza = 0
    for j in range(n):
        alto[j] = alto[j] + 1 if i > 0 and g[i - 1][j] == g[i][j] else 1
        if j > 0 and g[i][j] != g[i][j - 1]:       # cambia la letra
            pila = []
            empieza = j
        while pila and alto[pila[-1]] >= alto[j]:
            pila.pop()
        if pila:
            acaban[j] = acaban[pila[-1]] + alto[j] * (j - pila[-1])
        else:
            acaban[j] = alto[j] * (j - empieza + 1)
        pila.append(j)
        cuantos[ord(g[i][j]) - ord("A")] += acaban[j]
print(*cuantos, sep="\n")
