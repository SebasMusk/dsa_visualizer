"""---
titulo: Ir de a a b sin pisar c
problema: https://cses.fi/problemset/task/1705
original: Forbidden Cities
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hijos: grafo  # 2d_desigual dos_indices fila_crece list recorre_fila vecinos
  llegadas: grafo  # 2d_desigual fila_crece list
  entra: lista  # 1d list
  sale: lista  # 1d list
  bajo: lista  # 1d list
entrada: |
  6 6 4
  1 2
  2 3
  3 1
  3 4
  4 5
  4 6
  1 5 4
  5 6 4
  1 4 2
  2 4 3
salida: |
  NO
  NO
  YES
  NO
---"""
# Al quitar c, los hijos de c en el recorrido que no tienen cómo subir más arriba se quedan sueltos con lo
# suyo. Se mira en qué trozo cae a y en cuál b: el de uno de esos hijos, o el de fuera.
import sys
from bisect import bisect_right

sys.setrecursionlimit(300000)


def dfs(u, padre):
    global reloj
    reloj += 1
    entra[u] = bajo[u] = reloj
    for v in ady[u]:
        if v == padre:
            continue
        if entra[v]:
            bajo[u] = min(bajo[u], entra[v])
        else:
            hijos[u].append(v)
            llegadas[u].append(reloj + 1)
            dfs(v, u)
            bajo[u] = min(bajo[u], bajo[v])
    sale[u] = reloj


def trozo(a, c):                            # sin c, ¿con quién se queda a? 0 es el de fuera
    if entra[a] < entra[c] or entra[a] > sale[c]:
        return 0
    hijo = hijos[c][bisect_right(llegadas[c], entra[a]) - 1]       # el hijo de c por el que se baja hasta a
    return 0 if bajo[hijo] < entra[c] else hijo


n, m, q = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
hijos = [[] for _ in range(n + 1)]
llegadas = [[] for _ in range(n + 1)]       # cuándo se entra en cada uno de sus hijos
entra, sale = [0] * (n + 1), [0] * (n + 1)
bajo = [0] * (n + 1)                        # lo más arriba que se llega desde lo de u con una arista
reloj = 0
dfs(1, 0)
for _ in range(q):
    a, b, c = map(int, input().split())
    puede = a != c and b != c and trozo(a, c) == trozo(b, c)
    print("YES" if puede else "NO")
