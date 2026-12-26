"""---
titulo: Rectángulos con el borde de una sola letra
problema: https://cses.fi/problemset/task/3418
original: Border Subgrid Count II
tema: completa
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  cuantos: lista  # 1d cuenta list
  igual: lista  # 1d list no_enteros
entrada: |
  4 2
  AAAB
  ABAB
  AAAB
  BBBB
salida: |
  21
  20
---"""
# Con la fila de arriba y la de abajo fijas, se va por las columnas mientras las dos filas tengan la misma
# letra. De ellas sirven de lado las que la tienen también en todo lo de en medio; con s de esas en un
# trozo salen s(s+1)/2 rectángulos.
n, k = map(int, input().split())
g = [input() for _ in range(n)]
cuantos = [0] * k
for arriba in range(n):
    igual = [True] * n                      # ¿la columna tiene la misma letra de arriba a abajo?
    for abajo in range(arriba, n):
        lados = 0
        for j in range(n):
            c = g[arriba][j]
            igual[j] = igual[j] and g[abajo][j] == c
            if g[abajo][j] != c or j > 0 and c != g[arriba][j - 1]:
                lados = 0
            if igual[j]:
                lados += 1
                cuantos[ord(c) - ord("A")] += lados
print(*cuantos, sep="\n")
