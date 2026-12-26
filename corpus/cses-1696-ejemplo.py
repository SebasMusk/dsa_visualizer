"""---
titulo: Parejas de baile: Kuhn
problema: https://cses.fi/problemset/task/1696
original: School Dance
tema: flujos
nivel: 2
autor: ejemplo
vistas:
  gusta: bipartito  # 2d_desigual bipartito fila_crece list recorre_fila
  pareja: lista  # 1d list
  vista: lista  # 1d list no_enteros
entrada: |
  4 4 7
  1 1
  1 2
  2 1
  3 1
  3 3
  4 3
  4 4
salida: |
  4
  2 1
  1 2
  3 3
  4 4
---"""
# Cada chico busca pareja. Si la que le gusta ya está cogida, se intenta que su pareja de ahora encuentre
# a otra.
import sys

sys.setrecursionlimit(10000)


def busca(a):
    for b in gusta[a]:
        if vista[b]:
            continue
        vista[b] = True
        if pareja[b] == 0 or busca(pareja[b]):
            pareja[b] = a
            return True
    return False


n, m, k = map(int, input().split())
gusta = [[] for _ in range(n + 1)]
for _ in range(k):
    a, b = map(int, input().split())
    gusta[a].append(b)
pareja = [0] * (m + 1)                      # pareja[b]: con quién baila b
cuantas = 0
for a in range(1, n + 1):
    vista = [False] * (m + 1)
    if busca(a):
        cuantas += 1
print(cuantas)
for b in range(1, m + 1):
    if pareja[b]:
        print(pareja[b], b)
