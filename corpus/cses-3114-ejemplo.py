"""---
titulo: De a a b, pasando por alguna moneda
problema: https://cses.fi/problemset/task/3114
original: Tree Coin Collecting I
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  cerca: lista  # 1d list raiz_negativa
  cola: cola  # 1d crece deque mengua
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hondo: lista  # 1d list
  sube: rejilla  # 2d dos_indices list salto_binario
  minimo: rejilla  # 2d dos_indices list
entrada: |
  6 3
  0 0 0 1 0 0
  1 2
  1 3
  3 4
  2 5
  5 6
  5 6
  6 3
  4 1
salida: |
  9
  6
  2
---"""
# El camino de a a b no se puede evitar; solo falta desviarse a por la moneda más cercana a él y volver.
# Un BFS desde todas las monedas dice lo cerca que está cada nodo, y con saltos de potencias de dos se
# busca el que más cerca está de los del camino.
import sys
from collections import deque

sys.setrecursionlimit(300000)
INF = 10**9


def dfs(u, padre):
    sube[0][u] = padre
    minimo[0][u] = cerca[u]
    for k in range(1, LOG):
        a = sube[k - 1][u]
        sube[k][u] = sube[k - 1][a]
        minimo[k][u] = min(minimo[k - 1][u], minimo[k - 1][a])
    for v in ady[u]:
        if v != padre:
            hondo[v] = hondo[u] + 1
            dfs(v, u)


n, q = map(int, input().split())
LOG = n.bit_length()
cerca = [-1] * (n + 1)
cola = deque()
for u, c in enumerate(map(int, input().split()), 1):
    if c:
        cerca[u] = 0
        cola.append(u)
ady = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
while cola:
    u = cola.popleft()
    for v in ady[u]:
        if cerca[v] < 0:
            cerca[v] = cerca[u] + 1
            cola.append(v)
hondo = [0] * (n + 1)
sube = [[0] * (n + 1) for _ in range(LOG)]
minimo = [[INF] * (n + 1) for _ in range(LOG)]             # minimo[k][u]: de u a su antepasado 2^k, sin contarlo a él
dfs(1, 0)
for _ in range(q):
    a, b = map(int, input().split())
    mejor, largo = INF, hondo[a] + hondo[b]
    if hondo[a] < hondo[b]:
        a, b = b, a
    for k in range(LOG - 1, -1, -1):
        if hondo[a] - (1 << k) >= hondo[b]:
            mejor = min(mejor, minimo[k][a])
            a = sube[k][a]
    for k in range(LOG - 1, -1, -1):
        if sube[k][a] != sube[k][b]:
            mejor = min(mejor, minimo[k][a], minimo[k][b])
            a, b = sube[k][a], sube[k][b]
    if a != b:
        mejor = min(mejor, cerca[a], cerca[b])
        a = sube[0][a]
    mejor = min(mejor, cerca[a])
    print(largo - 2 * hondo[a] + 2 * mejor)
