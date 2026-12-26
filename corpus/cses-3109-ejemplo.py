"""---
titulo: Las k sumas más pequeñas de m números
problema: https://cses.fi/problemset/task/3109
original: K Subset Sums II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list seguidos
  pq: monticulo  # 2d heapq tuple_list
entrada: |
  6 3 8
  4 1 7 2 9 3
salida: |
  6 7 8 9 10 11 12 12
---"""
# Con los números ordenados, la más pequeña es la de los m primeros. Las demás salen de mover: primero el
# último, luego el penúltimo sin pasarse de él… Así cada grupo sale de uno solo que suma menos, y un
# montículo los va dando en orden.
from heapq import heappush, heappop

n, m, k = map(int, input().split())
x = sorted(map(int, input().split()))
pq = [(sum(x[:m]), m - 1, m - 1, n - 1)]    # (suma, el que se mueve, dónde está, hasta dónde puede llegar)
for _ in range(k):
    suma, cual, donde, tope = heappop(pq)
    print(suma, end=" ")
    if donde < tope:
        heappush(pq, (suma + x[donde + 1] - x[donde], cual, donde + 1, tope))
    if cual > 0 and donde > cual:           # ese se queda, y empieza el anterior
        heappush(pq, (suma + x[cual] - x[cual - 1], cual - 1, cual, donde - 1))
print()
