"""---
titulo: Cuántos distintos hay en un rango
problema: https://cses.fi/problemset/task/1734
original: Distinct Values Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  acaban: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
  bit: fenwick  # 1d cuenta list lowbit1
  respuesta: lista  # 1d list
  ultima: mapa  # map mapa
entrada: |
  7 3
  3 2 3 1 2 5 3
  1 3
  2 5
  1 7
salida: |
  2
  3
  4
---"""
# De izquierda a derecha, solo cuenta la última aparición de cada número. Las consultas se responden al
# llegar a su final.
def suma(i, x):
    while i <= n:
        bit[i] += x
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


n, q = map(int, input().split())
a = [0] + list(map(int, input().split()))
acaban = [[] for _ in range(n + 1)]         # consultas por su extremo derecho
for i in range(q):
    l, r = map(int, input().split())
    acaban[r].append((l, i))
bit = [0] * (n + 1)
respuesta = [0] * q
ultima = {}
for r in range(1, n + 1):
    if a[r] in ultima:
        suma(ultima[a[r]], -1)
    ultima[a[r]] = r
    suma(r, +1)
    for l, i in acaban[r]:
        respuesta[i] = hasta(r) - hasta(l - 1)
print(*respuesta, sep="\n")
