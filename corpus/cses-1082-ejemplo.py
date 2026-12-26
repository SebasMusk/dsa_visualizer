"""---
titulo: La suma de los divisores de todos hasta n
problema: https://cses.fi/problemset/task/1082
original: Sum of Divisors
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  20
salida: |
  339
---"""
# El divisor d está en n/d números, así que aporta d · (n/d). Y n/d vale lo mismo en tramos enteros de d:
# se suma cada tramo de golpe, y no hay más de 2·√n.
def suma(a, b):                             # a + (a+1) + … + b
    return (b - a + 1) * (a + b) // 2


n = int(input())
total = 0
d = 1
while d <= n:
    veces = n // d
    hasta = n // veces                      # el último d que da el mismo cociente
    total += suma(d, hasta) * veces
    d = hasta + 1
print(total % (10**9 + 7))
