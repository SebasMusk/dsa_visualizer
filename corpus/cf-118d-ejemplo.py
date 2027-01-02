"""---
titulo: Filas sin demasiados iguales seguidos
problema: https://codeforces.com/problemset/problem/118/D
original: Caesar's Legions
tema: dp
nivel: 3
autor: ejemplo
vistas:
  formas: rejilla  # 2d dos_indices list
entrada: |
  3 4 2 2
salida: |
  18
---"""
# formas[a][b][c]: filas con a soldados y b jinetes que acaban en un bloque de soldados (c = 0) o de
# jinetes (c = 1). El último bloque mide de 1 a k, y lo de antes tiene que acabar en el otro tipo.
MOD = 10**8
n1, n2, k1, k2 = map(int, input().split())
formas = [[[0, 0] for _ in range(n2 + 1)] for _ in range(n1 + 1)]
formas[0][0] = [1, 1]
for a in range(n1 + 1):
    for b in range(n2 + 1):
        soldado, jinete = formas[a][b]
        for l in range(1, min(a, k1) + 1):
            soldado += formas[a - l][b][1]
        for l in range(1, min(b, k2) + 1):
            jinete += formas[a][b - l][0]
        formas[a][b] = [soldado % MOD, jinete % MOD]
print(sum(formas[n1][n2]) % MOD)
