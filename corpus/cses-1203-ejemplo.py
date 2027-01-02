"""---
titulo: Por qué ciudades pasan todas las rutas más baratas
problema: https://cses.fi/problemset/task/1203
original: Visiting Cities
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  ida: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  vuelta: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  q: monticulo  # 2d heapq parejas tuple_list
  desde: lista  # 1d fija list no_enteros
  hasta: lista  # 1d fija list no_enteros
  utiles: lista  # 2d crece dos_indices ordena parejas seguidos tuple_list
  res: lista  # 1d crece list
entrada: |
  5 6
  1 2 1
  1 3 2
  2 4 3
  3 4 2
  4 5 1
  2 5 9
salida: |
  3
  1 4 5
---"""
# Con la distancia desde 1 y hasta n se sabe qué vuelos sirven. Puestas las ciudades útiles por su
# distancia, una es obligatoria si está sola a esa distancia y ningún vuelo útil le pasa por encima, de
# una más cercana a una más lejana.
from heapq import heappush, heappop

INF = float("inf")


def dijkstra(ady, s):
    dist = [INF] * (n + 1)
    dist[s] = 0
    q = [(0, s)]
    while q:
        d, u = heappop(q)
        if d > dist[u]:
            continue
        for v, c in ady[u]:
            if d + c < dist[v]:
                dist[v] = d + c
                heappush(q, (dist[v], v))
    return dist


n, m = map(int, input().split())
ida = [[] for _ in range(n + 1)]
vuelta = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b, c = map(int, input().split())
    ida[a].append((b, c))
    vuelta[b].append((a, c))
desde, hasta = dijkstra(ida, 1), dijkstra(vuelta, n)
utiles = []                                 # (distancia, ciudad)
for u in range(1, n + 1):
    if desde[u] + hasta[u] == desde[n]:
        utiles.append((desde[u], u))
utiles.sort()
lejos = 0                                   # lo más lejos que llega un vuelo útil de las ya vistas
res = []
for i in range(len(utiles)):
    d, u = utiles[i]
    sola = (i == 0 or utiles[i - 1][0] < d) and (i + 1 == len(utiles) or utiles[i + 1][0] > d)
    if sola and lejos <= d:
        res.append(u)
    for v, c in ida[u]:
        if d + c + hasta[v] == desde[n]:
            lejos = max(lejos, d + c)
print(len(res))
print(*sorted(res))
