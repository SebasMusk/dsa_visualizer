"""---
titulo: Cuántos caminos pasan por cada nodo
problema: https://cses.fi/problemset/task/1136
original: Counting Paths
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sube: rejilla  # 2d dos_indices list
  hondo: lista  # 1d list
  pasa: lista  # 1d cuenta list
entrada: |
  6 3
  1 2
  1 3
  3 4
  3 5
  5 6
  2 4
  4 6
  1 5
salida: |
  2 1 3 2 2 1
---"""
# Diferencias en un árbol: cada camino a-b suma 1 en a y en b, y resta 1 en su LCA y otro en el padre del
# LCA. Al final, lo de cada nodo es la suma de su subárbol.
import sys

sys.setrecursionlimit(300000)


def dfs(u, p):
    sube[0][u] = p
    hondo[u] = hondo[p] + 1
    for j in range(1, LOG):
        sube[j][u] = sube[j - 1][sube[j - 1][u]]
    for v in adj[u]:
        if v != p:
            dfs(v, u)


def lca(a, b):
    if hondo[a] < hondo[b]:
        a, b = b, a
    for j in range(LOG - 1, -1, -1):
        if hondo[a] - (1 << j) >= hondo[b]:
            a = sube[j][a]
    if a == b:
        return a
    for j in range(LOG - 1, -1, -1):
        if sube[j][a] != sube[j][b]:
            a, b = sube[j][a], sube[j][b]
    return sube[0][a]


def acumula(u):
    for v in adj[u]:
        if v != sube[0][u]:
            acumula(v)
            pasa[u] += pasa[v]


n, q = map(int, input().split())
LOG = n.bit_length()                        # más de n niveles no hay
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
sube = [[0] * (n + 1) for _ in range(LOG)]  # sube[j][u]: el antepasado de u que está 2^j más arriba
hondo, pasa = [0] * (n + 1), [0] * (n + 1)
dfs(1, 0)
for _ in range(q):
    a, b = map(int, input().split())
    c = lca(a, b)
    pasa[a] += 1
    pasa[b] += 1
    pasa[c] -= 1
    pasa[sube[0][c]] -= 1
acumula(1)
print(*pasa[1:])
