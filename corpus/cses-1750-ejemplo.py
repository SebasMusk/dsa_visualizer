"""---
titulo: Muchos teletransportes: saltos de potencias de 2
problema: https://cses.fi/problemset/task/1750
original: Planets Queries I
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  va: lista  # 1d fija list
  piden: lista  # 2d fija parejas tuple_list
  salto: rejilla  # 2d crece dos_indices list
  antes: lista  # 1d list
entrada: |
  6 3
  2 3 4 2 6 5
  1 5
  5 2
  4 13
salida: |
  3
  5
  2
---"""
# salto[j][u]: dónde se acaba tras 2^j teletransportes. Dos saltos de 2^(j-1) hacen uno de 2^j.
n, q = map(int, input().split())
va = [0] + list(map(int, input().split()))
piden = [tuple(map(int, input().split())) for _ in range(q)]
LOG = max(k for u, k in piden).bit_length()                    # los bits que tiene el viaje más largo
salto = [va]
for j in range(1, LOG):
    antes = salto[j - 1]
    salto.append([antes[antes[u]] for u in range(n + 1)])
for u, k in piden:
    for j in range(LOG):
        if k >> j & 1:                      # k en binario dice qué saltos dar
            u = salto[j][u]
    print(u)
