"""---
titulo: El jefe que está k niveles por encima
problema: https://cses.fi/problemset/task/1687
original: Company Queries I
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  arriba: rejilla  # 2d crece dos_indices list
  antes: lista  # 1d list
entrada: |
  7 4
  1 1 2 4 4 5
  7 3
  6 2
  3 2
  7 1
salida: |
  2
  2
  -1
  5
---"""
# arriba[j][u]: a quién se llega subiendo 2^j niveles. Para subir k, se dan los saltos que dicen los bits
# de k.
n, q = map(int, input().split())
LOG = n.bit_length()                        # más de n niveles no hay
arriba = [[0, 0] + list(map(int, input().split()))]
for j in range(1, LOG):
    antes = arriba[j - 1]
    arriba.append([antes[antes[u]] for u in range(n + 1)])
for _ in range(q):
    u, k = map(int, input().split())
    for j in range(LOG):
        if k >> j & 1:
            u = arriba[j][u]
    print(u if u else -1)
