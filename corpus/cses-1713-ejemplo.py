"""---
titulo: Cuántos divisores tiene
problema: https://cses.fi/problemset/task/1713
original: Counting Divisors
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  divisores: lista  # 1d cuenta list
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
# Al revés: en vez de buscar los divisores de cada número, cada d se apunta en todos sus múltiplos. Son
# N/1 + N/2 + N/3 + … vueltas: unas N·log N.
n = int(input())
x = [int(input()) for _ in range(n)]
mayor = max(x)
divisores = [0] * (mayor + 1)               # cuántos se han encontrado ya
for d in range(1, mayor + 1):
    for m in range(d, mayor + 1, d):
        divisores[m] += 1
for v in x:
    print(divisores[v])
