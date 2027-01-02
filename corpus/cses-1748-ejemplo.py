"""---
titulo: Cuántas subsecuencias crecientes hay
problema: https://cses.fi/problemset/task/1748
original: Increasing Subsequence II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  valores: lista  # 1d fija list
  s: fenwick  # 1d list lowbit1
entrada: |
  6
  20 10 40 30 10 50
salida: |
  19
---"""
# Las que acaban en x son x sola más todas las que acababan en algo menor. Un Fenwick suma «las que acaban
# en menores».
from bisect import bisect_left

MOD = 10**9 + 7
n = int(input())
a = list(map(int, input().split()))
valores = sorted(set(a))
s = [0] * (len(valores) + 1)
total = 0
for x in a:
    puesto = bisect_left(valores, x) + 1
    acaban = 1
    i = puesto - 1
    while i > 0:
        acaban += s[i]
        i -= i & -i
    i = puesto
    while i < len(s):
        s[i] = (s[i] + acaban) % MOD
        i += i & -i
    total += acaban
print(total % MOD)
