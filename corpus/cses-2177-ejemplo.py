"""---
titulo: Calles de un solo sentido, y poder ir a todas partes
problema: https://cses.fi/problemset/task/2177
original: Strongly Connected Edges
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  entra: lista  # 1d list
  bajo: lista  # 1d list
  sentido: lista  # 2d crece parejas tuple_list
entrada: |
  5 6
  1 2
  2 3
  3 1
  3 4
  4 5
  5 1
salida: |
  1 2
  2 3
  3 1
  3 4
  4 5
  5 1
---"""
# Se recorre en profundidad: las aristas del árbol hacia abajo, y las que vuelven a un antepasado, hacia
# arriba. Funciona si no hay puentes: por debajo de cada arista del árbol tiene que haber alguna que suba
# más.
import sys

sys.setrecursionlimit(300000)


def dfs(u, padre):
    global reloj, puente
    reloj += 1
    entra[u] = bajo[u] = reloj
    for v in ady[u]:
        if v == padre:
            continue
        if entra[v] == 0:
            sentido.append((u, v))
            dfs(v, u)
            bajo[u] = min(bajo[u], bajo[v])
            if bajo[v] > entra[u]:
                puente = True
        elif entra[v] < entra[u]:
            sentido.append((u, v))
            bajo[u] = min(bajo[u], entra[v])


n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
entra, bajo = [0] * (n + 1), [0] * (n + 1)
sentido = []
reloj, puente = 0, False
dfs(1, 0)
if puente or reloj < n:
    print("IMPOSSIBLE")
else:
    for a, b in sentido:
        print(a, b)
