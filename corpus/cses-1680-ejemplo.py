"""---
titulo: La ruta con más ciudades
problema: https://cses.fi/problemset/task/1680
original: Longest Flight Route
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  grado: lista  # 1d cuenta list
  dp: lista  # 1d list
  anterior: lista  # 1d list salta
  q: cola  # 1d crece deque mengua
  ruta: lista  # 1d crece list
entrada: |
  6 7
  1 2
  1 3
  2 4
  3 4
  4 6
  3 5
  5 4
salida: |
  5
  1 3 5 4 6
---"""
# En un grafo sin ciclos, el camino más largo es una DP en orden topológico.
from collections import deque

n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
grado = [0] * (n + 1)
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    grado[b] += 1
dp = [-1] * (n + 1)                         # -1: no se llega desde la ciudad 1
anterior = [0] * (n + 1)
dp[1] = 1
q = deque(u for u in range(1, n + 1) if grado[u] == 0)
while q:
    u = q.popleft()
    for v in adj[u]:
        if dp[u] != -1 and dp[u] + 1 > dp[v]:
            dp[v] = dp[u] + 1
            anterior[v] = u
        grado[v] -= 1
        if grado[v] == 0:
            q.append(v)
if dp[n] == -1:
    print("IMPOSSIBLE")
else:
    ruta = []
    u = n
    while u != 0:
        ruta.append(u)
        u = anterior[u]
    ruta.reverse()
    print(dp[n])
    print(*ruta)
