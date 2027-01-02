"""---
titulo: Que de cada nodo salga un número par
problema: https://cses.fi/problemset/task/2179
original: Even Outdegree Edges
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  visto: lista  # 1d list
  salen: lista  # 1d cuenta list
  sentido: lista  # 2d crece parejas tuple_list
entrada: |
  5 6
  1 2
  2 3
  1 3
  3 4
  4 5
  2 5
salida: |
  3 1
  5 2
  5 4
  3 4
  2 3
  2 1
---"""
# Las aristas que no son del árbol, como sea. Luego, de abajo arriba, cada nodo decide la que le une a su
# padre: si le salen impares, la saca él; si no, que la saque el padre. Todos quedan pares menos quizá la
# raíz, y entonces es que las aristas de su trozo son impares.
import sys

sys.setrecursionlimit(300000)


def pon(a, b):
    sentido.append((a, b))
    salen[a] += 1


def dfs(u, padre):
    visto[u] = 1                            # 1: abierto, 2: acabado
    for v in ady[u]:
        if visto[v] == 0:
            dfs(v, u)
        elif v != padre and visto[v] == 1:  # a un antepasado
            pon(u, v)
    visto[u] = 2
    if padre == 0:
        return
    if salen[u] % 2 == 1:
        pon(u, padre)
    else:
        pon(padre, u)


n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
visto, salen = [0] * (n + 1), [0] * (n + 1)
sentido = []
bien = True
for u in range(1, n + 1):
    if visto[u] == 0:
        dfs(u, 0)
        if salen[u] % 2 == 1:
            bien = False
if bien:
    for a, b in sentido:
        print(a, b)
else:
    print("IMPOSSIBLE")
