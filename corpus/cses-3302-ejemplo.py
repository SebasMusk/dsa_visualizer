"""---
titulo: Cuántos grupos tienen justo esa media
problema: https://cses.fi/problemset/task/3302
original: Subsets with Fixed Average
tema: dp
nivel: 2
autor: ejemplo
vistas:
  suben: lista  # 1d list
  bajan: lista  # 1d list
  f: lista  # 1d fija list
entrada: |
  6 4
  2 5 4 3 7 6
salida: |
  9
---"""
# Se le quita la media a cada número: ahora hay que contar los grupos que suman cero. Con los positivos
# por un lado y los negativos por otro, para cada suma se juntan los grupos de unos y de otros; y los que
# eran iguales a la media doblan las maneras.
MOD = 10**9 + 7
n, a = map(int, input().split())
suben, bajan = [1], [1]                     # cuántos grupos suman s
iguales = 1
for x in map(int, input().split()):
    x -= a
    if x == 0:
        iguales = iguales * 2 % MOD
        continue
    f = suben if x > 0 else bajan
    x = abs(x)
    f += [0] * x
    for s in range(len(f) - 1, x - 1, -1):
        f[s] = (f[s] + f[s - x]) % MOD
total = 0
for s in range(min(len(suben), len(bajan))):
    total += suben[s] * bajan[s]
print((total * iguales - 1) % MOD)
