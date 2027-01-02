"""---
titulo: Billetes que valen para toda una compañía
problema: https://cses.fi/problemset/task/3158
original: Bus Companies
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  precio: lista  # 1d fija list
  ady: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  q: monticulo  # 2d heapq parejas tuple_list
entrada: |
  5 3
  3 5 2
  2
  1 2
  3
  1 4 5
  3
  2 3 4
salida: |
  0 3 5 5 5
---"""
# Unir todas las ciudades de una compañía entre sí serían demasiadas aristas. Mejor un nodo por compañía:
# subir a él cuesta el billete, y bajar en cualquiera de sus ciudades es gratis.
from heapq import heappush, heappop

n, m = map(int, input().split())
precio = list(map(int, input().split()))
ady = [[] for _ in range(n + m + 1)]        # las compañías van de n + 1 a n + m
for i in range(m):
    k = int(input())
    for u in map(int, input().split()):
        ady[u].append((n + 1 + i, precio[i]))
        ady[n + 1 + i].append((u, 0))
dist = [float("inf")] * (n + m + 1)
dist[1] = 0
q = [(0, 1)]
while q:
    d, u = heappop(q)
    if d > dist[u]:
        continue
    for v, c in ady[u]:
        if d + c < dist[v]:
            dist[v] = d + c
            heappush(q, (dist[v], v))
print(*dist[1:n + 1])
