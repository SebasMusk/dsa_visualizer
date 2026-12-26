"""---
titulo: El mayor divisor común de una pareja
problema: https://cses.fi/problemset/task/1081
original: Common Divisors
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  veces: lista  # 1d cuenta list
entrada: |
  5
  3 14 15 7 9
salida: |
  7
---"""
# Para cada d, del más grande al más pequeño, se cuentan sus múltiplos en la lista: con dos basta. Sumando
# n/1 + n/2 + n/3 + … salen unas n·log n vueltas.
n = int(input())
a = list(map(int, input().split()))
mayor = max(a)
veces = [0] * (mayor + 1)
for x in a:
    veces[x] += 1
for d in range(mayor, 0, -1):
    multiplos = 0
    for m in range(d, mayor + 1, d):
        multiplos += veces[m]
    if multiplos >= 2:
        print(d)
        break
