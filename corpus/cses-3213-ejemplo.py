"""---
titulo: Dos jarras y justo x litros
problema: https://cses.fi/problemset/task/3213
original: Water Containers Moves
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  dist: rejilla  # malla map mapa
  previo: mapa  # grupos map mapa_listas
  pq: monticulo  # 2d heapq tuple_list
  pasos: lista  # crece list textos
entrada: |
  3 5 1
salida: |
  4 11
  FILL A
  MOVE A B
  FILL A
  MOVE A B
---"""
# Un estado son los litros que hay en cada jarra, y pasar de uno a otro cuesta el agua que se mueve: Dijkstra. Se apunta de dónde viene cada estado para poder contar los pasos.
import heapq

a, b, x = map(int, input().split())
dist = {(0, 0): 0}
previo = {}
pq = [(0, 0, 0)]
meta = None
while pq:
    d, p, q = heapq.heappop(pq)
    if d > dist[p, q]:
        continue
    if p == x:
        meta = (p, q)
        break
    ida, vuelta = min(p, b - q), min(q, a - p)          # lo que se puede pasar de una a otra
    for paso, agua, np, nq in [("FILL A", a - p, a, q), ("FILL B", b - q, p, b), ("EMPTY A", p, 0, q), ("EMPTY B", q, p, 0),
                               ("MOVE A B", ida, p - ida, q + ida), ("MOVE B A", vuelta, p + vuelta, q - vuelta)]:
        if agua > 0 and d + agua < dist.get((np, nq), float("inf")):
            dist[np, nq] = d + agua
            previo[np, nq] = (p, q, paso)
            heapq.heappush(pq, (d + agua, np, nq))
if meta is None:
    print(-1)
else:
    pasos = []
    p, q = meta
    while (p, q) != (0, 0):
        p, q, paso = previo[p, q]
        pasos.append(paso)
    print(len(pasos), dist[meta])
    print(*reversed(pasos), sep="\n")
