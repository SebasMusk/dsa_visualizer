"""---
titulo: Un ciclo en un grafo dirigido
problema: https://cses.fi/problemset/task/1678
original: Round Trip II
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  color: lista  # 1d list
  camino: lista  # 1d crece list mengua
entrada: |
  5 6
  1 2
  2 5
  1 3
  3 4
  4 5
  5 3
salida: |
  4
  5 3 4 5
---"""
# Tres colores: 0 sin ver, 1 en el camino actual, 2 acabado. Una flecha a un nodo en curso cierra un
# ciclo.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    color[u] = 1
    camino.append(u)
    for v in adj[u]:
        if color[v] == 1:
            camino.append(v)
            return True
        if color[v] == 0 and dfs(v):
            return True
    color[u] = 2
    camino.pop()
    return False


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
color = [0] * (n + 1)
camino = []
if any(color[u] == 0 and dfs(u) for u in range(1, n + 1)):
    ini = camino.index(camino[-1])          # lo de antes solo lleva hasta el ciclo
    camino = camino[ini:]
    print(len(camino))
    print(*camino)
else:
    print("IMPOSSIBLE")
