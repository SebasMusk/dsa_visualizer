"""---
titulo: Clientes a la vez en un restaurante
problema: https://cses.fi/problemset/task/1619
original: Restaurant Customers
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  sucesos: lista  # 2d crece ordena parejas tuple_list
entrada: |
  4
  5 8
  2 4
  3 9
  6 10
salida: |
  3
---"""
# Cada llegada suma 1 y cada salida resta 1. Con todo en orden, solo hay que ir sumando.
n = int(input())
sucesos = []
for _ in range(n):
    llega, sale = map(int, input().split())
    sucesos.append((llega, +1))
    sucesos.append((sale, -1))
sucesos.sort()
dentro = mejor = 0
for hora, cambio in sucesos:
    dentro += cambio
    mejor = max(mejor, dentro)
print(mejor)
