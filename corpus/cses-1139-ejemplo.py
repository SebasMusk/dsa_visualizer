"""---
titulo: Colores distintos: el pequeño en el grande
problema: https://cses.fi/problemset/task/1139
original: Distinct Colors
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  colores: cubetas  # 2d_desigual entre_si fila_crece intercambia list no_nodos recorre_fila
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  distintos: lista  # 1d list
entrada: |
  6
  2 3 2 2 1 3
  1 2
  1 3
  3 4
  3 5
  5 6
salida: |
  3 1 3 1 2 1
---"""
# Cada nodo junta los conjuntos de sus hijos volcando siempre el pequeño en el grande: cada vez que un
# color se mueve, su conjunto crece al menos el doble, así que se mueve pocas veces.
import sys

sys.setrecursionlimit(300000)


def dfs(u, p):
    for v in adj[u]:
        if v == p:
            continue
        dfs(v, u)
        if len(colores[v]) > len(colores[u]):
            colores[u], colores[v] = colores[v], colores[u]
        for c in colores[v]:
            colores[u].add(c)
        colores[v].clear()
    distintos[u] = len(colores[u])


n = int(input())
colores = [set()] + [{c} for c in map(int, input().split())]
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
distintos = [0] * (n + 1)
dfs(1, 0)
print(*distintos[1:])
