"""---
titulo: Edificios que se ven desde la izquierda
problema: https://cses.fi/problemset/task/3304
original: Visible Buildings Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  h: lista  # 1d fija list
  desde: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
  res: lista  # 1d list
  pila: pila  # 1d crece list mengua
entrada: |
  6 3
  4 1 2 2 3 5
  1 6
  2 5
  3 4
salida: |
  2
  3
  1
---"""
# Las consultas se contestan de la que empieza más a la derecha a la que empieza más a la izquierda. La
# pila guarda, desde cada edificio, los que se ven: el siguiente más alto, el siguiente más alto que ese…
# Los que caen antes de b se buscan.
from bisect import bisect_left

n, q = map(int, input().split())
h = [0] + list(map(int, input().split()))
desde = [[] for _ in range(n + 1)]
for k in range(q):
    a, b = map(int, input().split())
    desde[a].append((b, k))
res = [0] * q
pila = []                                   # de abajo arriba, posiciones cada vez menores: en negativo, para poder buscar
for i in range(n, 0, -1):
    while pila and h[-pila[-1]] <= h[i]:
        pila.pop()
    pila.append(-i)
    for b, k in desde[i]:
        res[k] = len(pila) - bisect_left(pila, -b)
print(*res, sep="\n")
