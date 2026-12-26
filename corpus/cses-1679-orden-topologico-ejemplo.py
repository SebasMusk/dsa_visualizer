"""---
titulo: Orden topológico
problema: https://cses.fi/problemset/task/1679
original: Course Schedule
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  grado: lista  # 1d cuenta list
  cola: cola  # 1d crece deque mengua
  orden: lista  # 1d crece list
entrada: |
  7 8
  1 3
  2 3
  3 4
  3 5
  4 6
  5 6
  6 7
  2 5
salida: |
  1 2 3 4 5 6 7
---"""
# Se puede hacer ya lo que no espera a nadie: lo que tiene grado 0. Al hacerlo, los de después esperan a
# uno menos, y los que se queden a 0 pasan a la cola. Si al final falta alguno por salir, es que hay un
# ciclo.
from collections import deque

n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
grado = [0] * (n + 1)
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b)
    grado[b] += 1
cola = deque()
for u in range(1, n + 1):
    if grado[u] == 0:
        cola.append(u)
orden = []
while cola:
    u = cola.popleft()
    orden.append(u)
    for v in g[u]:
        grado[v] -= 1
        if grado[v] == 0:
            cola.append(v)
if len(orden) < n:
    print("IMPOSSIBLE")
else:
    print(*orden)
