"""---
titulo: Cuántos valores entre c y d hay en un tramo
problema: https://cses.fi/problemset/task/3163
original: Range Interval Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  orden: lista  # 1d fija list
  en: cubetas  # 2d_desigual fila_crece filas_ajenas list recorre_fila
  bit: fenwick  # 1d cuenta list lowbit1
  res: lista  # 1d cuenta list
entrada: |
  6 3
  3 7 1 9 4 3
  1 6 3 5
  2 4 1 7
  3 3 2 9
salida: |
  3
  2
  0
---"""
# Cuántos hay hasta b menos cuántos hay hasta a - 1. Así cada consulta son dos preguntas sobre prefijos:
# se recorre el array una vez, metiendo cada valor en un Fenwick, y al pasar por cada posición se
# contestan las suyas. Los valores, numerados de menor a mayor.
from bisect import bisect_right


def suma(i):
    while i <= n:
        bit[i] += 1
        i += i & -i


def hasta(i):
    total = 0
    while i > 0:
        total += bit[i]
        i -= i & -i
    return total


n, q = map(int, input().split())
x = list(map(int, input().split()))
orden = sorted(x)                           # el número de un valor es cuántos no pasan de él
en = [[] for _ in range(n + 1)]             # en cada posición: (consulta, signo, c, d)
for k in range(q):
    a, b, c, d = map(int, input().split())
    c, d = bisect_right(orden, c - 1), bisect_right(orden, d)
    en[a - 1].append((k, -1, c, d))
    en[b].append((k, 1, c, d))
bit = [0] * (n + 1)
res = [0] * q
for i in range(1, n + 1):
    suma(bisect_right(orden, x[i - 1]))
    for k, signo, c, d in en[i]:
        res[k] += signo * (hasta(d) - hasta(c))
print(*res, sep="\n")
