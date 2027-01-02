"""---
titulo: Una espiral de números
problema: https://cses.fi/problemset/task/1071
original: Number Spiral
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  2 3
  1 1
  4 2
  3 4
salida: |
  8
  1
  15
  12
---"""
# La casilla está en el borde de un cuadrado de lado k = max(fila, columna), que acaba en k². Desde ahí se
# retrocede lo que falte: según k sea par o impar, el borde se recorre en un sentido o en el otro.
for _ in range(int(input())):
    fila, columna = map(int, input().split())
    k = max(fila, columna)
    empieza = (k - 1) ** 2
    if k % 2 == 0:
        pasos = 2 * k - columna if fila > columna else fila
    else:
        pasos = 2 * k - fila if columna > fila else columna
    print(empieza + pasos)
