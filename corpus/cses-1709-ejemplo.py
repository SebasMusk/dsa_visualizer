"""---
titulo: Quitar todas las monedas con pocas filas y columnas
problema: https://cses.fi/problemset/task/1709
original: Coin Grid
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  g: bipartito  # 2d_desigual bipartito crece list no_nodos recorre_fila
  s: texto  # str texto
  pareja: lista  # 1d list
  tiene: lista  # 1d list no_enteros
  vista_f: lista  # 1d list no_enteros
  vista_c: lista  # 1d list no_enteros
entrada: |
  4
  .o.o
  .o..
  o.oo
  .o..
salida: |
  3
  1 1
  2 2
  1 3
---"""
# Cada moneda une su fila con su columna. Las filas y columnas que hacen falta son tantas como parejas se
# puedan formar (teorema de König). Para saber cuáles, se busca otra vez desde las filas sin pareja:
# sirven las filas a las que no se llega y las columnas a las que sí.
import sys

sys.setrecursionlimit(10000)


def busca(f):
    vista_f[f] = True
    for c in g[f]:
        if vista_c[c]:
            continue
        vista_c[c] = True
        if pareja[c] == 0 or busca(pareja[c]):
            pareja[c] = f
            return True
    return False


n = int(input())
g = [[]]
for _ in range(n):
    s = input()
    g.append([c + 1 for c in range(n) if s[c] == "o"])
pareja = [0] * (n + 1)                      # pareja[c]: la fila que se ha quedado la columna c
tiene = [False] * (n + 1)
for f in range(1, n + 1):
    vista_f, vista_c = [False] * (n + 1), [False] * (n + 1)
    tiene[f] = busca(f)
vista_f, vista_c = [False] * (n + 1), [False] * (n + 1)
for f in range(1, n + 1):
    if not tiene[f]:
        busca(f)
print(tiene.count(True))
for i in range(1, n + 1):
    if not vista_f[i]:
        print(1, i)
    if vista_c[i]:
        print(2, i)
