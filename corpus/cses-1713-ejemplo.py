"""---
titulo: Cuántos divisores tiene
problema: https://cses.fi/problemset/task/1713
original: Counting Divisors
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  divisores: lista  # 1d crece list
entrada: |
  4
  16
  17
  18
  36
salida: |
  5
  2
  6
  9
---"""
# Los divisores van por parejas, d y x / d: basta con mirar hasta la raíz de x.
for _ in range(int(input())):
    x = int(input())
    divisores = []
    d = 1
    while d * d <= x:
        if x % d == 0:
            divisores.append(d)
            if d * d != x:
                divisores.append(x // d)
        d += 1
    print(len(divisores))
