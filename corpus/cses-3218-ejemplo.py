"""---
titulo: Cuántos saltos necesita el caballo, sin recorrer el tablero
problema: https://cses.fi/problemset/task/3218
original: Knight Moves Queries
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  5
  2 3
  2 2
  6 4
  8 8
  40 13
salida: |
  1
  4
  4
  6
  21
---"""
# Lejos de la esquina, el caballo avanza de tres en tres si las dos distancias se parecen, y si no, de dos
# en dos por la larga. Lo que sobra se corrige con unos pocos saltos, y hay dos casos que se salen de la
# regla: al lado, y en diagonal pegado a la esquina.
def saltos(a, b):
    if a < b:
        a, b = b, a
    if (a, b) == (1, 0):
        return 3
    if (a, b) == (1, 1) or (a, b) == (2, 2):               # el (1, 1), porque no puede salirse del tablero
        return 4
    d = a - b
    if b > d:
        return d + 2 * ((b - d + 2) // 3)
    return d - 2 * ((d - b) // 4)


for _ in range(int(input())):
    x, y = map(int, input().split())
    print(saltos(x - 1, y - 1))
