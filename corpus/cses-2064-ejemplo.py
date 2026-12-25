"""---
titulo: Cuántos paréntesis correctos: Catalan
problema: https://cses.fi/problemset/task/2064
original: Bracket Sequences I
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  c: lista  # 1d cuenta list
entrada: |
  10
salida: |
  42
---"""
# c[n]: el primer paréntesis se cierra dejando i parejas dentro y n - 1 - i detrás. Se prueban todos los i.
n = int(input())
if n % 2:
    print(0)
else:
    m = n // 2
    c = [1] + [0] * m
    for k in range(1, m + 1):
        for i in range(k):
            c[k] += c[i] * c[k - 1 - i]
    print(c[m] % (10 ** 9 + 7))
