"""---
titulo: Las más oficinas posibles, a distancia d
problema: https://cses.fi/problemset/task/1752
original: Creating Offices
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  orden: lista  # 1d cola_a_mano crece list
  padre: lista  # 1d list
  cerca: lista  # 1d list
  oficinas: lista  # 1d crece list
  q: cola  # 1d crece deque mengua
entrada: |
  7 3
  1 2
  2 3
  2 4
  1 5
  5 6
  6 7
salida: |
  2
  7 4
---"""
# Voraz: se miran las ciudades de la más honda a la menos, y se pone oficina si las que hay están lejos.
# La más honda que quede siempre se puede poner: si otra le estorbara después, estaría más arriba.
# cerca[u] es lo que hay de u a la oficina más cercana; al poner una solo se avisa a las que mejoran.
from collections import deque

n, d = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
orden, padre = [1], [0] * (n + 1)
for u in orden:                             # crece mientras se recorre: es un BFS
    for v in ady[u]:
        if v != padre[u]:
            padre[v] = u
            orden.append(v)
cerca = [d] * (n + 1)
oficinas = []
for s in reversed(orden):
    if cerca[s] < d:
        continue
    oficinas.append(s)
    cerca[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in ady[u]:
            if cerca[u] + 1 < cerca[v]:
                cerca[v] = cerca[u] + 1
                q.append(v)
print(len(oficinas))
print(*oficinas)
