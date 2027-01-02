"""---
titulo: Sumas acumuladas
problema: https://cses.fi/problemset/task/1646
original: Static Range Sum Queries
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  pre: lista  # 1d crece list
entrada: |
  7 2
  3 1 4 1 5 9 2
  2 5
  1 7
salida: |
  11
  25
---"""
# pre[i]: lo que suman los i primeros. Un tramo es lo que hay hasta su final menos lo que hay antes de su
# principio: cada consulta es una resta.
n, q = map(int, input().split())
pre = [0]
for x in map(int, input().split()):
    pre.append(pre[-1] + x)
for _ in range(q):
    l, r = map(int, input().split())
    print(pre[r] - pre[l - 1])
