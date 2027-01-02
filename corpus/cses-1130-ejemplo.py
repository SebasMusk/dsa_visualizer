"""---
titulo: Parejas en un árbol
problema: https://cses.fi/problemset/task/1130
original: Tree Matching
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  cogido: lista  # 1d list no_enteros
entrada: |
  7
  1 2
  1 3
  3 4
  3 5
  5 6
  5 7
salida: |
  3
---"""
# De las hojas hacia arriba: si un nodo y su padre están libres, se emparejan. Con las hojas nunca se
# pierde nada.
import sys

sys.setrecursionlimit(300000)


def dfs(u, padre):
    global parejas
    for v in adj[u]:
        if v == padre:
            continue
        dfs(v, u)
        if not cogido[u] and not cogido[v]:
            cogido[u] = cogido[v] = True
            parejas += 1


n = int(input())
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
cogido = [False] * (n + 1)
parejas = 0
dfs(1, 0)
print(parejas)
