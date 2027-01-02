"""---
titulo: Caminos de k aristas: descomposición en centroides
problema: https://cses.fi/problemset/task/2080
original: Fixed-Length Paths I
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  tam: lista  # 1d cuenta list
  fuera: lista  # 1d list no_enteros
  cuantos: lista  # 1d cuenta list
entrada: |
  6 2
  1 2
  2 3
  2 4
  3 5
  5 6
salida: |
  5
---"""
# Los caminos que pasan por el centroide se cuentan juntando ramas: por cada nodo a distancia d, los que
# ya había a distancia k - d. Luego se quita el centroide y se hace lo mismo en cada trozo.
import sys

sys.setrecursionlimit(300000)


def mide(u, p):
    tam[u] = 1
    for v in adj[u]:
        if v != p and not fuera[v]:
            tam[u] += mide(v, u)
    return tam[u]


def centroide(u, p, todos):
    for v in adj[u]:
        if v != p and not fuera[v] and tam[v] > todos // 2:
            return centroide(v, u, todos)
    return u


def rama(u, p, d, suma):
    global total
    if d > k:
        return
    if suma:
        cuantos[d] += 1
    else:
        total += cuantos[k - d]
    for v in adj[u]:
        if v != p and not fuera[v]:
            rama(v, u, d + 1, suma)


def parte(u):
    global cuantos
    todos = mide(u, 0)
    if todos <= k:                          # un camino de k aristas pasa por k + 1 nodos: aquí no cabe
        return
    c = centroide(u, 0, todos)
    fuera[c] = True
    cuantos = [1] + [0] * k                 # cuantos[d]: nodos ya vistos a distancia d del centroide
    for v in adj[c]:
        if not fuera[v]:
            rama(v, c, 1, False)            # primero cuenta y luego se apunta: no junta dos nodos de la misma rama
            rama(v, c, 1, True)
    for v in adj[c]:
        if not fuera[v]:
            parte(v)


n, k = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
tam, fuera = [0] * (n + 1), [False] * (n + 1)
total = 0
parte(1)
print(total)
