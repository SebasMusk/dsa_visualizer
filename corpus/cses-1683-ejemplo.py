"""---
titulo: Reinos: componentes fuertes con Kosaraju
problema: https://cses.fi/problemset/task/1683
original: Planets and Kingdoms
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  rev: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vis: lista  # 1d list no_enteros
  orden: lista  # 1d crece list
  reino: lista  # 1d list
entrada: |
  6 7
  1 2
  2 3
  3 1
  3 4
  4 5
  5 4
  6 5
salida: |
  3
  2 2 2 3 3 1
---"""
# Dos DFS: el primero apunta en qué orden se acaban los nodos; el segundo, con las flechas al revés y
# empezando por el último que acabó, no se puede salir de cada componente.
import sys

sys.setrecursionlimit(300000)


def dfs1(u):
    vis[u] = True
    for v in adj[u]:
        if not vis[v]:
            dfs1(v)
    orden.append(u)


def dfs2(u, k):
    reino[u] = k
    for v in rev[u]:
        if reino[v] == 0:
            dfs2(v, k)


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
rev = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    rev[b].append(a)
vis = [False] * (n + 1)
orden = []
for u in range(1, n + 1):
    if not vis[u]:
        dfs1(u)
reino = [0] * (n + 1)
k = 0
for u in reversed(orden):
    if reino[u] == 0:
        k += 1
        dfs2(u, k)
print(k)
print(*reino[1:])
