"""---
titulo: La subsecuencia común más larga de dos permutaciones
problema: https://cses.fi/problemset/task/3404
original: Permutation Subsequence
tema: dp
nivel: 3
autor: ejemplo
vistas:
  b: lista  # 1d fija list
  sitio: mapa  # fija map mapa
  fin: lista  # 1d crece list
  res: lista  # 1d crece list
entrada: |
  7 5
  4 1 6 2 7 3 5
  1 4 2 3 5
salida: |
  4
  1 2 3 5
---"""
# Se cambia cada número de la primera por el sitio que ocupa en la segunda. Una subsecuencia común es
# entonces una creciente, y la más larga se saca con búsquedas binarias.
from bisect import bisect_left

n, m = map(int, input().split())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
sitio = {x: j for j, x in enumerate(b)}
previo = [-1] * n
fin, donde = [], []                         # donde[k]: el i en el que acaba la mejor de k + 1; fin[k], su sitio en b
for i in range(n):
    if a[i] not in sitio:                   # no está en la segunda
        continue
    k = bisect_left(fin, sitio[a[i]])
    if k > 0:
        previo[i] = donde[k - 1]
    if k == len(fin):
        fin.append(sitio[a[i]])
        donde.append(i)
    else:
        fin[k] = sitio[a[i]]
        donde[k] = i
res = []
i = donde[-1]
while i >= 0:
    res.append(a[i])
    i = previo[i]
res.reverse()
print(len(res))
print(*res)
