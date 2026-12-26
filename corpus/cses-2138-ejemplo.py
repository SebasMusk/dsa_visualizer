"""---
titulo: A cuántos se llega desde cada uno: bitset
problema: https://cses.fi/problemset/task/2138
original: Reachable Nodes
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  llega: lista  # 1d list
entrada: |
  6 7
  1 2
  1 3
  2 4
  3 4
  4 6
  5 3
  5 6
salida: |
  5 3 3 2 4 1
---"""
# llega[u] es un entero tan largo como haga falta, con un 1 por cada vértice al que se llega desde u. Al volver de v, un solo OR añade todos los suyos.
import sys

sys.setrecursionlimit(300000)


def visita(u):
    llega[u] = 1 << u
    for v in adj[u]:
        if llega[v] == 0:
            visita(v)
        llega[u] |= llega[v]


n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
llega = [0] * (n + 1)
for u in range(1, n + 1):
    if llega[u] == 0:
        visita(u)
    print(bin(llega[u]).count("1"), end=" ")
print()
