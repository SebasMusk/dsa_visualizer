"""---
titulo: Lo que suma el camino hasta la raíz
problema: https://cses.fi/problemset/task/1138
original: Path Queries
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  valor: lista  # 1d list
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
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
  2 4
  1 3 2
  2 4
salida: |
  11
  8
---"""
# El valor de un nodo cuenta para todos los que tiene debajo, y en el orden de visita esos van seguidos.
# Cambiar un nodo es sumar algo a un tramo, y preguntar por un camino, mirar una sola posición: un Fenwick
# de diferencias.
import sys

sys.setrecursionlimit(300000)


def suma(i, x):
    while i <= n:
        bit[i] += x
        i += i & -i


def mira(i):
    total = 0
    while i > 0:
        total += bit[i]
        i -= i & -i
    return total


def dfs(u, padre):
    global reloj
    reloj += 1
    entra[u] = reloj
    for v in g[u]:
        if v != padre:
            dfs(v, u)
    sale[u] = reloj


def cambia(u, x):
    suma(entra[u], x)
    suma(sale[u] + 1, -x)


n, q = map(int, input().split())
valor = [0] + list(map(int, input().split()))
g = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
entra, sale = [0] * (n + 1), [0] * (n + 1)
reloj = 0
dfs(1, 0)
bit = [0] * (n + 1)
for u in range(1, n + 1):
    cambia(u, valor[u])
for _ in range(q):
    que, s, *x = map(int, input().split())
    if que == 1:
        cambia(s, x[0] - valor[s])
        valor[s] = x[0]
    else:
        print(mira(entra[s]))
