"""---
titulo: Flujo máximo con Dinic
problema: https://cses.fi/problemset/task/1694
original: Download Speed
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual dos_indices fila_crece list no_nodos recorre_fila vecinos
  aristas: lista  # 2d crece cuenta de_un_grafo dos_indices list parejas
  nivel: lista  # 1d list
  q: cola  # 1d crece deque mengua
  ptr: lista  # 1d cuenta list
entrada: |
  4 5
  1 2 3
  2 4 2
  1 3 4
  3 4 5
  2 3 3
salida: |
  7
---"""
# BFS reparte los nodos por niveles y DFS manda flujo solo de un nivel al siguiente, hasta que no cabe
# más.
import sys
from collections import deque

sys.setrecursionlimit(10000)


def une(a, b, c):                           # la i y la i ^ 1 son la misma, de ida y de vuelta
    adj[a].append(len(aristas))
    aristas.append([b, c])
    adj[b].append(len(aristas))
    aristas.append([a, 0])


def bfs():
    nivel = [-1] * (n + 1)
    nivel[1] = 0
    q = deque([1])
    while q:
        u = q.popleft()
        for i in adj[u]:
            v, cap = aristas[i]
            if cap > 0 and nivel[v] == -1:
                nivel[v] = nivel[u] + 1
                q.append(v)
    return nivel


def dfs(u, llega):
    if u == n:
        return llega
    while ptr[u] < len(adj[u]):             # lo que ya no sirve no se vuelve a mirar
        i = adj[u][ptr[u]]
        v, cap = aristas[i]
        if cap > 0 and nivel[v] == nivel[u] + 1:
            pasa = dfs(v, min(llega, cap))
            if pasa > 0:
                aristas[i][1] -= pasa
                aristas[i ^ 1][1] += pasa
                return pasa
        ptr[u] += 1
    return 0


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
aristas = []                                # [a dónde va, lo que cabe]
for _ in range(m):
    a, b, c = map(int, input().split())
    une(a, b, c)
total = 0
nivel = bfs()
while nivel[n] != -1:
    ptr = [0] * (n + 1)
    pasa = dfs(1, 10**18)
    while pasa > 0:
        total += pasa
        pasa = dfs(1, 10**18)
    nivel = bfs()
print(total)
