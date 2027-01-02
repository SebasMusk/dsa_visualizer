"""---
titulo: Cuántos unos se escriben contando hasta n
problema: https://cses.fi/problemset/task/1146
original: Counting Bits
tema: bits
nivel: 2
autor: ejemplo
vistas:
entrada: |
  13
salida: |
  25
---"""
# En cada columna de bits los números van por ciclos: p ceros y p unos. Se cuentan los ciclos enteros que caben de 0 a n, y lo que asome del último.
n = int(input())
total = 0
p = 1
while p <= n:
    enteros, resto = divmod(n + 1, 2 * p)
    total += enteros * p + max(0, resto - p)
    p *= 2
print(total)
