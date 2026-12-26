"""---
titulo: Sumas en un subárbol: recorrido de Euler
problema: https://cses.fi/problemset/task/1137
original: Subtree Queries
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  valor: lista  # 1d list
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  entra: lista  # 1d list
  sale: lista  # 1d list
  bit: fenwick  # 1d cuenta list lowbit1
  x[]: lista  # 1d list
entrada: |
  5 3
  4 2 5 2 1
  1 2
  1 3
  3 4
  3 5
  2 3
  1 5 3
  2 3
salida: |
  8
  10
---"""
# En el orden en que los visita el DFS, los nodos de un subárbol van seguidos: de entra[u] a sale[u]. Así,
# sumar un subárbol es sumar un tramo de una lista, y eso lo hace un Fenwick.
import sys

sys.setrecursionlimit(300000)


def suma(i, x):
    while i <= n:
        bit[i] += x
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


def dfs(u, p):
    global reloj
    reloj += 1
    entra[u] = reloj
    for v in adj[u]:
        if v != p:
            dfs(v, u)
    sale[u] = reloj


n, q = map(int, input().split())
valor = [0] + list(map(int, input().split()))
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
entra, sale = [0] * (n + 1), [0] * (n + 1)
reloj = 0
dfs(1, 0)
bit = [0] * (n + 1)
for u in range(1, n + 1):
    suma(entra[u], valor[u])
for _ in range(q):
    tipo, u, *x = map(int, input().split())
    if tipo == 1:
        suma(entra[u], x[0] - valor[u])
        valor[u] = x[0]
    else:
        print(hasta(sale[u]) - hasta(entra[u] - 1))
