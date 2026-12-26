"""---
titulo: Pasar por todos los teletransportes: camino de Euler
problema: https://cses.fi/problemset/task/1693
original: Teleporters Path
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d fila_crece fila_mengua list recorre_fila vecinos
  sobran: lista  # 1d cuenta list
  camino: lista  # 1d crece list
entrada: |
  5 6
  1 2
  1 3
  2 4
  2 5
  3 1
  4 2
salida: |
  1 3 1 2 4 2 5
---"""
# Lo mismo, con flechas y de 1 a n: de 1 sale una más de las que entran, en n entra una más, y en los
# demás son iguales.
import sys

sys.setrecursionlimit(500000)


def dfs(u):
    while adj[u]:
        dfs(adj[u].pop())
    camino.append(u)


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
sobran = [0] * (n + 1)                      # las que salen menos las que entran
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    sobran[a] += 1
    sobran[b] -= 1
camino = []
if all(sobran[u] == (u == 1) - (u == n) for u in range(1, n + 1)):
    dfs(1)
if len(camino) == m + 1:
    print(*reversed(camino))
else:
    print("IMPOSSIBLE")
