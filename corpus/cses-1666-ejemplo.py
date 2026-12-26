"""---
titulo: Unir ciudades: componentes con DFS
problema: https://cses.fi/problemset/task/1666
original: Building Roads
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vis: lista  # 1d list no_enteros
  uno: lista  # 1d crece list
entrada: |
  7 5
  1 2
  2 3
  1 3
  4 5
  6 7
salida: |
  2
  1 4
  4 6
---"""
# Cada DFS desde un nodo sin visitar recorre un grupo entero. Para unirlos basta una carretera entre cada
# dos seguidos.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    vis[u] = True
    for v in adj[u]:
        if not vis[v]:
            dfs(v)


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
vis = [False] * (n + 1)
uno = []                                    # un nodo de cada grupo
for u in range(1, n + 1):
    if vis[u]:
        continue
    uno.append(u)
    dfs(u)
print(len(uno) - 1)
for i in range(1, len(uno)):
    print(uno[i - 1], uno[i])
