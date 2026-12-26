"""---
titulo: Ciudades imprescindibles: puntos de articulación
problema: https://cses.fi/problemset/task/2077
original: Necessary Cities
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  clave: lista  # 1d list no_enteros
  res: lista  # 1d fija identidad list
entrada: |
  7 8
  1 2
  2 3
  3 1
  3 4
  4 5
  5 6
  6 4
  5 7
salida: |
  3
  3 4 5
---"""
# Como los puentes, pero de nodos: u es imprescindible si algún hijo suyo no puede subir más arriba que u.
# La raíz del DFS lo es si tiene más de un hijo.
import sys

sys.setrecursionlimit(300000)


def dfs(u, padre):
    global reloj
    reloj += 1
    num[u] = low[u] = reloj
    hijos = 0
    for v in adj[u]:
        if v == padre:
            continue
        if num[v]:
            low[u] = min(low[u], num[v])
            continue
        dfs(v, u)
        hijos += 1
        low[u] = min(low[u], low[v])
        if padre and low[v] >= num[u]:
            clave[u] = True
    if not padre and hijos > 1:
        clave[u] = True


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
num, low = [0] * (n + 1), [0] * (n + 1)
clave = [False] * (n + 1)
reloj = 0
for u in range(1, n + 1):
    if num[u] == 0:
        dfs(u, 0)
res = [u for u in range(1, n + 1) if clave[u]]
print(len(res))
print(*res)
