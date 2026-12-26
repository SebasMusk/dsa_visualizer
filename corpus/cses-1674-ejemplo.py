"""---
titulo: Subordinados: DFS en un árbol
problema: https://cses.fi/problemset/task/1674
original: Subordinates
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  hijos: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sub: lista  # 1d cuenta list
entrada: |
  7
  1 1 2 3 3 3
salida: |
  6 1 3 0 0 0 0
---"""
# Los subordinados de uno son los suyos directos, más los que tenga cada uno de ellos. Se le pregunta
# primero a los de abajo: por eso se suma al volver de cada llamada.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    for v in hijos[u]:
        dfs(v)
        sub[u] += sub[v] + 1


n = int(input())
hijos = [[] for _ in range(n + 1)]
for i, jefe in enumerate(map(int, input().split()), 2):
    hijos[jefe].append(i)
sub = [0] * (n + 1)
dfs(1)
print(*sub[1:])
