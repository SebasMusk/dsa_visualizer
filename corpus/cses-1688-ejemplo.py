"""---
titulo: LCA con saltos de potencias de 2
problema: https://cses.fi/problemset/task/1688
original: Company Queries II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  up: rejilla  # 2d dos_indices list salta2 salto_binario
  prof: lista  # 1d list
entrada: |
  8 3
  1 1 2 2 3 4 4
  7 8
  5 7
  6 8
salida: |
  4
  2
  1
---"""
# up[v][j]: a quién se llega subiendo 2^j desde v, que son dos subidas de 2^(j-1). Para un LCA se igualan
# las alturas y luego suben los dos a la vez, con los saltos más grandes que aún los dejen en sitios
# distintos: el de justo encima es la respuesta.
n, q = map(int, input().split())
LOG = n.bit_length()                        # más de n niveles no hay
up = [[0] * LOG for _ in range(n + 1)]
prof = [0] * (n + 1)
up[1][0] = 1
for v, jefe in enumerate(map(int, input().split()), 2):
    up[v][0] = jefe
    prof[v] = prof[jefe] + 1
for j in range(1, LOG):
    for v in range(1, n + 1):
        up[v][j] = up[up[v][j - 1]][j - 1]
for _ in range(q):
    a, b = map(int, input().split())
    if prof[a] < prof[b]:
        a, b = b, a
    for j in range(LOG - 1, -1, -1):
        if prof[a] - (1 << j) >= prof[b]:
            a = up[a][j]
    if a != b:
        for j in range(LOG - 1, -1, -1):
            if up[a][j] != up[b][j]:
                a, b = up[a][j], up[b][j]
        a = up[a][0]
    print(a)
