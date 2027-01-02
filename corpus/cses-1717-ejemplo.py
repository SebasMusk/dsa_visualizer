"""---
titulo: Nadie se lleva su regalo: desarreglos
problema: https://cses.fi/problemset/task/1717
original: Christmas Party
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  d: lista  # 1d list
entrada: |
  7
salida: |
  1854
---"""
# El primero coge el regalo de otro (n - 1 maneras). Ese otro, o coge el del primero (quedan n - 2)
# o no (y es como si el del primero fuera el suyo: quedan n - 1).
n = int(input())
d = [1, 0] + [0] * n
for i in range(2, n + 1):
    d[i] = (i - 1) * (d[i - 1] + d[i - 2]) % (10 ** 9 + 7)
print(d[n])
