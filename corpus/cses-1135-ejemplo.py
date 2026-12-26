"""---
titulo: Distancia entre dos nodos
problema: https://cses.fi/problemset/task/1135
original: Distance Queries
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sube: rejilla  # 2d dos_indices list salta2 salto_binario
  hondo: lista  # 1d list
entrada: |
  7 3
  1 2
  1 3
  3 4
  3 5
  5 6
  5 7
  2 6
  4 7
  6 7
salida: |
  4
  3
  2
---"""
# dist(a, b) = hondo[a] + hondo[b] - 2 · hondo[lca]. El LCA, subiendo de potencia de 2 en potencia de 2.
import sys

sys.setrecursionlimit(300000)


def dfs(u, p):
    sube[u][0] = p
    for j in range(1, LOG):
        sube[u][j] = sube[sube[u][j - 1]][j - 1]
    for v in adj[u]:
        if v != p:
            hondo[v] = hondo[u] + 1
            dfs(v, u)


def lca(a, b):
    if hondo[a] < hondo[b]:
        a, b = b, a
    for j in range(LOG - 1, -1, -1):
        if hondo[a] - (1 << j) >= hondo[b]:
            a = sube[a][j]
    if a == b:
        return a
    for j in range(LOG - 1, -1, -1):
        if sube[a][j] != sube[b][j]:
            a, b = sube[a][j], sube[b][j]
    return sube[a][0]


n, q = map(int, input().split())
LOG = n.bit_length()                        # más de n niveles no hay
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
sube = [[0] * LOG for _ in range(n + 1)]    # sube[u][j]: el antepasado 2^j más arriba
hondo = [0] * (n + 1)
dfs(1, 0)
for _ in range(q):
    a, b = map(int, input().split())
    print(hondo[a] + hondo[b] - 2 * hondo[lca(a, b)])
