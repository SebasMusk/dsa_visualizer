"""---
titulo: Fenwick que empieza en 0
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  s: fenwick  # 1d cuenta list lowbit0
entrada: |
  7 2
  2 7 1 8 2 8 1
  0 4
  2 7
salida: |
  18
  20
---"""
# El mismo Fenwick, con las posiciones desde 0: s[i] guarda la suma de un trozo que acaba en i. Con pos |=
# pos + 1 se pasa al siguiente trozo que contiene pos, y con pos &= pos - 1 se salta el que se acaba de
# sumar.
def update(pos, dif):
    while pos < n:
        s[pos] += dif
        pos |= pos + 1


def query(pos):                             # suma de [0, pos)
    res = 0
    while pos > 0:
        res += s[pos - 1]
        pos &= pos - 1
    return res


n, q = map(int, input().split())
s = [0] * n
for i, x in enumerate(map(int, input().split())):
    update(i, x)
for _ in range(q):
    l, r = map(int, input().split())
    print(query(r) - query(l))
