"""---
titulo: Las k sumas más pequeñas
problema: https://cses.fi/problemset/task/3108
original: K Subset Sums I
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list seguidos
  res: lista  # 1d crece list
  pq: monticulo  # 2d heapq parejas tuple_list
entrada: |
  4 7
  5 -2 3 1
salida: |
  -2 -1 0 1 1 2 3
---"""
# La más pequeña de todas lleva solo los negativos. Meter un positivo o sacar un negativo la sube lo que
# valga sin signo: es lo mismo que con todos positivos. Ordenados, de cada suma salen dos: añadir el
# siguiente, o cambiar el último que lleva por el siguiente. Una cola de prioridad las da en orden.
from heapq import heappush, heappop

n, k = map(int, input().split())
x = list(map(int, input().split()))
menor = sum(v for v in x if v < 0)
x = sorted(abs(v) for v in x)
res = [menor]
pq = [(menor + x[0], 0)]                    # (suma, último que lleva)
for _ in range(k - 1):
    s, i = heappop(pq)
    res.append(s)
    if i + 1 < n:
        heappush(pq, (s + x[i + 1], i + 1))
        heappush(pq, (s + x[i + 1] - x[i], i + 1))
print(*res)
