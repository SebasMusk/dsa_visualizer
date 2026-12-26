"""---
titulo: Elegir casillas, tantas por fila y por columna, que valgan lo máximo
problema: https://cses.fi/problemset/task/2131
original: Grid Puzzle II
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list no_nodos recorre_fila vecinos
  filas: lista  # 1d fija list
  columnas: lista  # 1d fija list
  aristas: lista  # 2d crece cuenta de_un_grafo dos_indices list
  dist: lista  # 1d list no_enteros
  por: lista  # 1d list
  dentro: lista  # 1d list no_enteros
  q: cola  # 1d crece deque mengua
  fila: lista  # 1d list no_enteros
entrada: |
  2
  1 1
  1 1
  3 5
  4 2
salida: |
  9
  .X
  X.
---"""
# De cada fila salen tantas unidades de flujo como casillas hay que elegir, y a cada columna llegan las
# suyas; por una casilla pasa una, y resta lo que vale. El flujo de coste mínimo es la mejor elección, si
# cabe todo.
from collections import deque


def une(u, v, cabe, coste):                 # la de ida es par, y la de vuelta la siguiente
    g[u].append(len(aristas))
    aristas.append([v, cabe, coste])
    g[v].append(len(aristas))
    aristas.append([u, 0, -coste])


def barato():                               # lo que cuesta llegar a cada uno, y por qué arista
    dist, por = [INF] * (2 * n + 2), [-1] * (2 * n + 2)
    dentro = [False] * (2 * n + 2)
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        dentro[u] = False
        for i in g[u]:
            v, cabe, c = aristas[i]
            if cabe == 0 or dist[u] + c >= dist[v]:
                continue
            dist[v] = dist[u] + c
            por[v] = i
            if not dentro[v]:
                q.append(v)
                dentro[v] = True
    return dist[t], por


INF = float("inf")
n = int(input())
s, t = 2 * n, 2 * n + 1
aristas = []
g = [[] for _ in range(2 * n + 2)]
filas = list(map(int, input().split()))
columnas = list(map(int, input().split()))
for i in range(n):
    une(s, i, filas[i], 0)
    une(n + i, t, columnas[i], 0)
for i in range(n):
    for j, c in enumerate(map(int, input().split())):
        une(i, n + j, 1, -c)
faltan, total = sum(filas), 0
while faltan > 0:
    coste, por = barato()
    if coste == INF:
        break
    v = t
    while v != s:
        aristas[por[v]][1] -= 1
        aristas[por[v] ^ 1][1] += 1
        v = aristas[por[v] ^ 1][0]
    faltan -= 1
    total += coste
if faltan > 0:
    print(-1)
else:
    print(-total)
    for i in range(n):
        fila = ["."] * n
        for k in g[i]:
            if k % 2 == 0 and aristas[k][1] == 0:
                fila[aristas[k][0] - n] = "X"
        print("".join(fila))
