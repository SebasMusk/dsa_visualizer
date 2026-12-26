"""---
titulo: Ordenar una rejilla de 3 por 3 intercambiando vecinos
problema: https://cses.fi/problemset/task/1670
original: Swap Game
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  dist: mapa  # map mapa
  q: cola  # crece deque mengua textos
  u: texto  # str texto
entrada: |
  2 1 3
  4 5 6
  7 9 8
salida: |
  2
---"""
# Cada manera de colocar los números es un nodo, y cada intercambio, una arista. Un BFS desde la del
# principio encuentra la ordenada en los menos cambios posibles.
from collections import deque

meta = "123456789"
s = "".join(input().replace(" ", "") for _ in range(3))
dist = {s: 0}
q = deque([s])
while meta not in dist:
    u = q.popleft()
    for i in range(9):
        for j in (i + 1, i + 3):            # con el de la derecha y con el de abajo
            if i % 3 == 2 if j == i + 1 else i >= 6:
                continue
            v = u[:i] + u[j] + u[i + 1:j] + u[i] + u[j + 1:]
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
print(dist[meta])
