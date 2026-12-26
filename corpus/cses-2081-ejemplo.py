"""---
titulo: Caminos de entre a y b pasos: del pequeño al grande
problema: https://cses.fi/problemset/task/2081
original: Fixed-Length Paths II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  mio: cola  # 1d cuenta deque
  suyo: cola  # 1d crece deque seguidos
entrada: |
  6 2 3
  1 2
  2 3
  3 4
  3 5
  1 6
salida: |
  8
---"""
# Cada nodo guarda cuántos tiene debajo a cada distancia, acumulado. Al juntar dos hijos, se recorre el que llega menos hondo y se pega en el otro: en total cada nodo se copia una
# vez. En la deque, bajar un nivel es poner uno delante.
import sys
from collections import deque

sys.setrecursionlimit(300000)


def dfs(u, padre):                          # d[i]: cuántos hay a distancia i o más
    global caminos
    mio = deque([1])
    for v in g[u]:
        if v == padre:
            continue
        suyo = dfs(v, u)
        suyo.appendleft(suyo[0])            # desde u están todos un paso más lejos
        if len(suyo) > len(mio):
            mio, suyo = suyo, mio
        suyo = list(suyo) + [0]
        for i in range(len(suyo) - 1):
            justo = suyo[i] - suyo[i + 1]   # los que están a distancia i
            cerca, lejos = max(k1 - i, 0), max(k2 - i + 1, 0)
            if cerca < len(mio):
                caminos += justo * mio[cerca]
            if lejos < len(mio):
                caminos -= justo * mio[lejos]
        for i in range(len(suyo) - 1):
            mio[i] += suyo[i]
    return mio


n, k1, k2 = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    g[a].append(b)
    g[b].append(a)
caminos = 0
dfs(1, 0)
print(caminos)
