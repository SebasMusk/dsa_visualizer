"""---
titulo: La cadena de bits más corta con n subsecuencias
problema: https://cses.fi/problemset/task/2430
original: Binary Subsequences
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  s: lista  # 1d crece list no_enteros
entrada: |
  11
salida: |
  0101
---"""
# Sean a y b uno más que las subsecuencias distintas que acaban en 0 y en 1. Añadir un 0 cambia a por a +
# b; añadir un 1, b por a + b. Es Euclides del revés: hay que llegar a que sumen n + 2, y se prueba con
# todos los repartos, a ver cuál se deshace en menos restas.
def restas(a, b):                           # cuántas hacen falta para llegar a (1, 1)
    total = 0
    while b > 0:
        total += a // b
        a, b = b, a % b
    return total - 1 if a == 1 else 10**9


n = int(input())
a = 1
menos = restas(1, n + 1)
for i in range(2, n + 2):
    r = restas(i, n + 2 - i)
    if r < menos:
        a, menos = i, r
b = n + 2 - a
s = []
while a != b:
    if a > b:
        s.append("0")
        a -= b
    else:
        s.append("1")
        b -= a
print("".join(reversed(s)))
