"""---
titulo: Cuántos grupos tienen máximo común divisor k
problema: https://cses.fi/problemset/task/3161
original: GCD Subsets
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  veces: lista  # 1d cuenta list
  grupos: lista  # 1d list
entrada: |
  6
  6 4 2 3 6 5
salida: |
  43 11 4 1 1 3
---"""
# De los múltiplos de k salen 2^c - 1 grupos, y su máximo común divisor es k o un múltiplo suyo. Empezando por el k más grande, esos otros ya se saben, y se restan.
MOD = 10 ** 9 + 7

n = int(input())
veces = [0] * (n + 1)
for v in map(int, input().split()):
    veces[v] += 1
grupos = [0] * (n + 1)
for k in range(n, 0, -1):
    c = sum(veces[k::k])
    grupos[k] = (pow(2, c, MOD) - 1 - sum(grupos[2 * k::k])) % MOD
print(*grupos[1:])
