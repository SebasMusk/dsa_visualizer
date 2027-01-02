"""---
titulo: Orden topológico con DFS
problema: https://cses.fi/problemset/task/1679
original: Course Schedule
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  estado: lista  # 1d list
  orden: lista  # 1d crece list
entrada: |
  6 6
  5 1
  1 2
  5 3
  3 2
  2 4
  6 4
salida: |
  6 5 3 1 2 4
---"""
# Un nodo se apunta cuando ya se ha acabado con todo lo que va detrás de él: leído al revés, es el orden.
import sys

sys.setrecursionlimit(10**6)
input = sys.stdin.readline
n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
estado = [0] * (n + 1)          # 0: sin ver, 1: en curso, 2: acabado
orden = []


def dfs(u):
    estado[u] = 1
    for v in adj[u]:
        if estado[v] == 1:      # se vuelve a algo que está en curso: hay un ciclo
            return False
        if estado[v] == 0 and not dfs(v):
            return False
    estado[u] = 2
    orden.append(u)
    return True


if all(estado[u] or dfs(u) for u in range(1, n + 1)):
    print(*reversed(orden))
else:
    print("IMPOSSIBLE")
