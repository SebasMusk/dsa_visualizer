"""---
titulo: La tienda más cercana, sin contar la de casa
problema: https://cses.fi/problemset/task/3303
original: Nearest Shops
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  tiendas: lista  # 1d fija list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  llegan: cubetas  # 2d_desigual dos_indices recorre_fila vecinos weighted_adj
  q: cola  # 2d crece deque mengua parejas
  otras: lista  # 1d list
entrada: |
  6 5 2
  2 5
  1 2
  2 3
  3 4
  4 5
  1 3
salida: |
  1 3 1 1 3 -1
---"""
# Un BFS que sale de todas las tiendas a la vez, recordando de cuál viene. Cada ciudad deja pasar a las
# dos primeras tiendas distintas que llegan: si una es la suya, queda la otra.
from collections import deque


def llega(u, tienda, dist):
    if len(llegan[u]) < 2 and tienda not in llegan[u]:
        llegan[u][tienda] = dist
        q.append((u, tienda))


n, m, k = map(int, input().split())
tiendas = list(map(int, input().split()))
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
llegan = [{} for _ in range(n + 1)]         # a qué distancia está cada tienda; dos como mucho
q = deque()                                 # (ciudad, tienda)
for t in tiendas:
    llega(t, t, 0)
while q:
    u, tienda = q.popleft()
    for v in ady[u]:
        llega(v, tienda, llegan[u][tienda] + 1)
for u in range(1, n + 1):
    otras = [d for t, d in llegan[u].items() if t != u]
    print(min(otras, default=-1), end=" ")
print()
