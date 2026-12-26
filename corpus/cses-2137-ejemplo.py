"""---
titulo: Rectángulos con las cuatro esquinas negras
problema: https://cses.fi/problemset/task/2137
original: Corner Subgrid Count
tema: bits
nivel: 2
autor: ejemplo
vistas:
  fila: lista  # 1d fija list
entrada: |
  4
  1011
  0110
  1111
  1010
salida: |
  6
---"""
# Para dos filas, las columnas en las que las dos tienen un 1 se pueden combinar de dos en dos. Con cada fila en un entero, tan largo como haga falta, contarlas es un & y contar
# unos: Python las mira todas de golpe.
n = int(input())
fila = [int(input(), 2) for _ in range(n)]
total = 0
for i in range(n):
    for j in range(i + 1, n):
        c = bin(fila[i] & fila[j]).count("1")
        total += c * (c - 1) // 2
print(total)
