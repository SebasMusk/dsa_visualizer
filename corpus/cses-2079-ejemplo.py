"""---
titulo: El centroide de un árbol
problema: https://cses.fi/problemset/task/2079
original: Finding a Centroid
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  tam: lista  # 1d cuenta list
entrada: |
  8
  1 2
  1 3
  3 4
  3 5
  5 6
  5 7
  7 8
salida: |
  3
---"""
# El nodo que, al quitarlo, no deja ningún trozo de más de la mitad. Se baja siempre hacia el hijo que
# pesa demasiado.
import sys

sys.setrecursionlimit(300000)


def mide(u, p):
    for v in adj[u]:
        if v != p:
            mide(v, u)
            tam[u] += tam[v]


def centroide(u, p):
    for v in adj[u]:
        if v != p and tam[v] > n // 2:
            return centroide(v, u)
    return u


n = int(input())
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
tam = [1] * (n + 1)
mide(1, 0)
print(centroide(1, 0))
