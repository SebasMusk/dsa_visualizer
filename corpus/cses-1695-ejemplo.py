"""---
titulo: Cortar las menos calles posibles
problema: https://cses.fi/problemset/task/1695
original: Police Chase
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  cap: matriz  # 2d cuenta dos_indices list matriz
  calles: aristas  # 2d aristas crece parejas tuple_list
  padre: lista  # 1d list salta
  q: cola  # 1d crece deque mengua
  corte: lista  # 2d crece parejas tuple_list
entrada: |
  5 6
  1 2
  1 3
  2 3
  2 4
  3 4
  4 5
salida: |
  1
  4 5
---"""
# Corte mínimo = flujo máximo. Al acabar, hay que cortar las calles que van de lo que todavía se alcanza
# desde 1 a lo que ya no.
from collections import deque


def bfs():
    padre = [0] * (n + 1)
    padre[1] = 1
    q = deque([1])
    while q:
        u = q.popleft()
        for v in range(1, n + 1):
            if padre[v] == 0 and cap[u][v] > 0:
                padre[v] = u
                q.append(v)
    return padre


n, m = map(int, input().split())
cap = [[0] * (n + 1) for _ in range(n + 1)]
calles = []
for _ in range(m):
    a, b = map(int, input().split())
    calles.append((a, b))
    cap[a][b] = cap[b][a] = 1
padre = bfs()
while padre[n]:
    v = n
    while v != 1:
        cap[padre[v]][v] -= 1
        cap[v][padre[v]] += 1
        v = padre[v]
    padre = bfs()
corte = []                                  # padre[u] != 0: la última búsqueda ha llegado a u
for a, b in calles:
    if (padre[a] != 0) != (padre[b] != 0):
        corte.append((a, b))
print(len(corte))
for a, b in corte:
    print(a, b)
