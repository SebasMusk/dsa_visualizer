"""---
titulo: Carreteras imprescindibles: puentes
problema: https://cses.fi/problemset/task/2076
original: Necessary Roads
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  puentes: lista  # 2d crece parejas tuple_list
entrada: |
  7 8
  1 2
  2 3
  3 1
  3 4
  4 5
  5 6
  6 4
  5 7
salida: |
  2
  5 7
  3 4
---"""
# low[u]: lo más arriba que se llega desde el subárbol de u con una sola arista de las que no son del
# árbol. Si desde v no se puede subir hasta u por otro sitio, la arista u-v es un puente.
import sys

sys.setrecursionlimit(300000)


def dfs(u, padre):
    global reloj
    reloj += 1
    num[u] = low[u] = reloj
    for v in adj[u]:
        if v == padre:
            continue
        if num[v]:
            low[u] = min(low[u], num[v])
            continue
        dfs(v, u)
        low[u] = min(low[u], low[v])
        if low[v] > num[u]:
            puentes.append((u, v))


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
num, low = [0] * (n + 1), [0] * (n + 1)
puentes = []
reloj = 0
for u in range(1, n + 1):
    if num[u] == 0:
        dfs(u, 0)
print(len(puentes))
for a, b in puentes:
    print(a, b)
