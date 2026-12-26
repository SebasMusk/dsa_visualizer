"""---
titulo: ¿Son el mismo árbol, aunque no se sepa la raíz?
problema: https://cses.fi/problemset/task/1701
original: Tree Isomorphism II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  numero: mapa  # map mapa
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vecinos: lista  # 1d list
  grado: lista  # 1d list
  hojas: lista  # 1d identidad list
  nuevas: lista  # 1d crece list
  formas: rejilla  # 2d crece list parejas
entrada: |
  1
  5
  1 2
  2 3
  3 4
  3 5
  4 1
  5 4
  2 5
  3 4
salida: |
  YES
---"""
# Dos árboles iguales tienen el mismo centro: lo que queda al ir quitando las hojas, capa a capa. Pueden
# ser uno o dos nodos. Con el centro de raíz, se comparan como si la tuvieran.
import sys

sys.setrecursionlimit(300000)


def forma(ady, u, padre):
    hijos = tuple(sorted(forma(ady, v, u) for v in ady[u] if v != padre))
    if hijos not in numero:
        numero[hijos] = len(numero)
    return numero[hijos]


def centro(ady):
    n = quedan = len(ady) - 1
    grado = [len(vecinos) for vecinos in ady]
    hojas = [u for u in range(1, n + 1) if grado[u] <= 1]
    while quedan > 2:
        quedan -= len(hojas)
        nuevas = []
        for u in hojas:
            for v in ady[u]:
                grado[v] -= 1
                if grado[v] == 1:
                    nuevas.append(v)
        hojas = nuevas
    return hojas


numero = {}
for _ in range(int(input())):
    n = int(input())
    formas = []
    for k in range(2):
        ady = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            a, b = map(int, input().split())
            ady[a].append(b)
            ady[b].append(a)
        formas.append({forma(ady, c, 0) for c in centro(ady)})
    print("YES" if formas[0] == formas[1] else "NO")
