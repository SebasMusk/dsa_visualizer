"""---
titulo: Encontrar un ciclo
problema: https://cses.fi/problemset/task/1669
original: Round Trip
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: lista  # 1d list salta
  vis: lista  # 1d list no_enteros
  ciclo: lista  # 1d crece list
entrada: |
  6 6
  1 2
  2 3
  3 4
  4 5
  5 3
  1 6
salida: |
  4
  3 5 4 3
---"""
# En el DFS, si un vecino ya está visitado y no es por donde hemos venido, se ha cerrado un ciclo.
import sys

sys.setrecursionlimit(300000)


def dfs(u):                                 # dónde se cierra un ciclo: (principio, final), o None
    vis[u] = True
    for v in adj[u]:
        if v == padre[u]:
            continue
        if vis[v]:
            return v, u
        padre[v] = u
        hay = dfs(v)
        if hay:
            return hay
    return None


def busca():
    for u in range(1, n + 1):
        if not vis[u]:
            hay = dfs(u)
            if hay:
                return hay
    return None


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
padre = [0] * (n + 1)
vis = [False] * (n + 1)
hay = busca()
if hay is None:
    print("IMPOSSIBLE")
else:
    ini, v = hay
    ciclo = [ini]                           # del final se sube por los padres hasta el principio
    while v != ini:
        ciclo.append(v)
        v = padre[v]
    ciclo.append(ini)
    print(len(ciclo))
    print(*ciclo)
