"""---
titulo: Subconjuntos cuyo and es k
problema: https://cses.fi/problemset/task/3141
original: And Subset Count
tema: bits
nivel: 3
autor: ejemplo
vistas:
  c: lista  # 1d cuenta list
entrada: |
  5
  3 1 5 3 4
salida: |
  14 11 0 3 2 1
---"""
# Primero, cuántos números tienen todos los bits de k (suma sobre los que lo contienen). Con c de esos hay
# 2^c - 1 subconjuntos cuyo and tiene al menos los bits de k; se quitan los que tienen alguno más,
# deshaciendo la misma suma.
MOD = 10**9 + 7
n = int(input())
tam = 1
while tam <= n:
    tam *= 2
c = [0] * tam
for x in map(int, input().split()):
    c[x] += 1
bit = 1
while bit < tam:
    for k in range(tam):
        if not k & bit:
            c[k] += c[k | bit]
    bit *= 2
c = [pow(2, x, MOD) - 1 for x in c]
bit = 1
while bit < tam:
    for k in range(tam):
        if not k & bit:
            c[k] = (c[k] - c[k | bit]) % MOD
    bit *= 2
print(*c[:n + 1])
