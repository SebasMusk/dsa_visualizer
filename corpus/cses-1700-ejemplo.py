"""---
titulo: ¿Son el mismo árbol, con la misma raíz?
problema: https://cses.fi/problemset/task/1700
original: Tree Isomorphism I
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  numero: mapa  # map mapa
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  res: lista  # 1d crece list
entrada: |
  1
  5
  1 2
  1 3
  3 4
  3 5
  1 4
  4 2
  1 3
  4 5
salida: |
  YES
---"""
# A cada nodo se le pone un número según cómo es lo que cuelga de él: los números de sus hijos, ordenados,
# dicen el suyo. Dos nodos con el mismo número tienen debajo lo mismo. Son iguales si las dos raíces
# coinciden.
import sys

sys.setrecursionlimit(300000)


def forma(u, padre):
    hijos = tuple(sorted(forma(v, u) for v in ady[u] if v != padre))
    if hijos not in numero:
        numero[hijos] = len(numero)
    return numero[hijos]


numero = {}                                 # los números de los hijos → el suyo
for _ in range(int(input())):
    n = int(input())
    res = []
    for k in range(2):
        ady = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            a, b = map(int, input().split())
            ady[a].append(b)
            ady[b].append(a)
        res.append(forma(1, 0))
    print("YES" if res[0] == res[1] else "NO")
