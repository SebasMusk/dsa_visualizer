"""---
titulo: La rejilla del mex es un XOR
problema: https://cses.fi/problemset/task/1157
original: Mex Grid Queries
tema: bits
nivel: 1
autor: ejemplo
vistas:
  rejilla: rejilla  # 2d cuenta dos_indices list
  vistos: lista  # 1d set
entrada: |
  6 4
salida: |
  6
---"""
# El menor número que no está ni a la izquierda ni encima es justo lo que vale una posición del Nim con dos montones: el XOR de la fila y la columna, contando desde 0. Rellenando una
# esquina se ve el dibujo, y con la fórmula no hace falta rellenar nada.
y, x = map(int, input().split())
print((y - 1) ^ (x - 1))

lado = 8
rejilla = [[0] * lado for _ in range(lado)]
for i in range(lado):
    for j in range(lado):
        vistos = set(rejilla[i][:j]) | {rejilla[k][j] for k in range(i)}
        while rejilla[i][j] in vistos:
            rejilla[i][j] += 1
