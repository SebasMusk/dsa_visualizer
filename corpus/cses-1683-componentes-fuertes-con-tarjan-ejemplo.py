"""---
titulo: Componentes fuertes con Tarjan
problema: https://cses.fi/problemset/task/1683
original: Planets and Kingdoms
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  comp: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  6 7
  1 2
  2 3
  3 1
  3 4
  4 5
  5 4
  6 5
salida: |
  3
  2 2 2 1 1 3
---"""
# low[u]: lo más antiguo a lo que se llega desde u sin salir de la pila. Si es él mismo, u cierra una
# componente.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    global reloj, comps
    reloj += 1
    num[u] = low[u] = reloj
    pila.append(u)
    for v in adj[u]:
        if num[v] == 0:
            dfs(v)
            low[u] = min(low[u], low[v])
        elif comp[v] == 0:                  # sigue en la pila
            low[u] = min(low[u], num[v])
    if low[u] != num[u]:
        return
    comps += 1
    while comp[u] == 0:
        comp[pila.pop()] = comps


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
num, low, comp = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
pila = []
reloj = comps = 0
for u in range(1, n + 1):
    if num[u] == 0:
        dfs(u)
print(comps)
print(*comp[1:])
