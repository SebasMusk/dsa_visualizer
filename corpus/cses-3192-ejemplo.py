"""---
titulo: Los k menores xor de un subconjunto
problema: https://cses.fi/problemset/task/3192
original: K Subset Xors
tema: bits
nivel: 3
autor: ejemplo
vistas:
  base: lista  # 1d crece list ordena
  res: lista  # 1d list
entrada: |
  4 9
  6 3 5 8
salida: |
  0 0 3 3 5 5 6 6 8
---"""
# Con una base en la que cada bit alto lo tiene uno solo, el i-ésimo valor sale de leer i en binario: qué
# elementos de la base se usan. Y cada uno se repite 2^(n - r) veces, porque los que no entraron en la
# base se pueden poner o no.
n, k = map(int, input().split())
base = []                                   # de menor a mayor
for x in map(int, input().split()):
    for b in reversed(base):
        x = min(x, x ^ b)
    if x == 0:
        continue
    base = [min(b, b ^ x) for b in base]    # los demás se quedan sin el bit alto de x
    base.append(x)
    base.sort()
veces = 2 ** (n - len(base))
res = []
i = 0
while len(res) < k:
    x = 0
    for j in range(len(base)):
        if i >> j & 1:
            x ^= base[j]
    res += [x] * min(veces, k - len(res))
    i += 1
print(*res)
