"""---
titulo: El curso 1 cuanto antes, y luego el 2…
problema: https://cses.fi/problemset/task/1757
original: Course Schedule II
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  antes: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  faltan: lista  # 1d cuenta list
  q: monticulo  # 1d heapq list
  orden: lista  # 1d crece list
entrada: |
  5 4
  4 1
  4 5
  3 2
  2 5
salida: |
  4 1 3 2 5
---"""
# Escoger siempre el menor que se pueda no vale: a veces hay que empezar por uno grande para llegar antes
# al 1. Se hace al revés, desde el final: el último será el mayor de los que nadie necesita después.
from heapq import heapify, heappush, heappop

n, m = map(int, input().split())
antes = [[] for _ in range(n + 1)]          # antes[b]: los que hay que hacer antes que b
faltan = [0] * (n + 1)                      # cuántos lo necesitan y aún no están puestos
for _ in range(m):
    a, b = map(int, input().split())
    antes[b].append(a)
    faltan[a] += 1
q = [-u for u in range(1, n + 1) if faltan[u] == 0]        # en negativo, para que salga antes el mayor
heapify(q)
orden = []
while q:
    u = -heappop(q)
    orden.append(u)
    for a in antes[u]:
        faltan[a] -= 1
        if faltan[a] == 0:
            heappush(q, -a)
orden.reverse()
print(*orden)
