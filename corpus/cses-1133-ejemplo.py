"""---
titulo: La suma de distancias desde cada nodo
problema: https://cses.fi/problemset/task/1133
original: Tree Distances II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  tam: lista  # 1d cuenta list
  suma: lista  # 1d cuenta list
entrada: |
  6
  1 2
  1 3
  3 4
  3 5
  5 6
salida: |
  9 13 7 11 9 13
---"""
# Al pasar la raíz de u a su hijo v, los del subárbol de v quedan 1 más cerca y los demás, 1 más lejos.
import sys

sys.setrecursionlimit(300000)


def baja(u, p, hondo):
    tam[u] = 1
    suma[1] += hondo
    for v in adj[u]:
        if v != p:
            baja(v, u, hondo + 1)
            tam[u] += tam[v]


def mueve(u, p):
    for v in adj[u]:
        if v != p:
            suma[v] = suma[u] - tam[v] + (n - tam[v])
            mueve(v, u)


n = int(input())
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
tam, suma = [0] * (n + 1), [0] * (n + 1)
baja(1, 0, 0)
mueve(1, 0)
print(*suma[1:])
