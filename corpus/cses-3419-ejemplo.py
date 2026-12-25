"""---
titulo: La rejilla del menor que falta
problema: https://cses.fi/problemset/task/3419
original: Mex Grid Construction
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  rejilla: rejilla  # 2d dos_indices list
  vistos: lista  # 1d crece set
entrada: |
  4
salida: |
  0 1 2 3
  1 0 3 2
  2 3 0 1
  3 2 1 0
---"""
# En cada casilla va el menor número que no está ni a su izquierda ni por encima. Se rellena en orden, buscándolo.
# (Fíjate en el dibujo: sale siempre i xor j.)
n = int(input())
rejilla = [[0] * n for _ in range(n)]
for i in range(n):
    for j in range(n):
        vistos = set(rejilla[i][:j])
        for k in range(i):
            vistos.add(rejilla[k][j])
        x = 0
        while x in vistos:
            x += 1
        rejilla[i][j] = x
for fila in rejilla:
    print(*fila)
