"""---
titulo: Habitaciones de hotel
problema: https://cses.fi/problemset/task/1164
original: Room Allocation
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  clientes: lista  # 2d crece ordena tuple_list
  habitacion: lista  # 1d list
  ocupadas: monticulo  # 2d dos_indices heapq parejas tuple_list
entrada: |
  6
  1 2
  2 4
  4 4
  5 9
  3 6
  7 8
salida: |
  3
  1 2 3 2 1 3
---"""
# Por orden de llegada. Si la habitación que antes se queda libre ya lo está, se aprovecha; si no, hace
# falta otra.
from heapq import heappush, heappop

n = int(input())
clientes = []
for i in range(n):
    llega, sale = map(int, input().split())
    clientes.append((llega, sale, i))
clientes.sort()
ocupadas = []                               # (cuándo se va, habitación)
habitacion = [0] * n
total = 0
for llega, sale, i in clientes:
    if ocupadas and ocupadas[0][0] < llega:
        habitacion[i] = heappop(ocupadas)[1]
    else:
        total += 1
        habitacion[i] = total
    heappush(ocupadas, (sale, habitacion[i]))
print(total)
print(*habitacion)
