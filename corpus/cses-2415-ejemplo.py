"""---
titulo: Grafos en los que de cada uno sale una flecha
problema: https://cses.fi/problemset/task/2415
original: Functional Graph Distribution
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  ciclos: rejilla  # 2d dos_indices list
  bosques: lista  # 1d list
entrada: |
  4
salida: |
  142
  95
  18
  1
---"""
# Se decide cuáles están en los ciclos: m de los n. Esos forman una permutación, con k ciclos (números de
# Stirling), y los demás cuelgan de ellos: hay m · n^(n-m-1) bosques con m raíces fijas.
MOD = 10**9 + 7
n = int(input())
c = [[1] + [0] * n for _ in range(n + 1)]
ciclos = [[0] * (n + 1) for _ in range(n + 1)]
ciclos[0][0] = 1
for m in range(1, n + 1):
    for k in range(1, m + 1):
        c[m][k] = (c[m - 1][k - 1] + c[m - 1][k]) % MOD
        # el nuevo, en un ciclo propio o detrás de cualquiera
        ciclos[m][k] = (ciclos[m - 1][k - 1] + (m - 1) * ciclos[m - 1][k]) % MOD
bosques = [0] * (n + 1)                     # bosques[m]: los de n con esos m como raíces
bosques[n] = 1
for m in range(1, n):
    bosques[m] = m * pow(n, n - m - 1, MOD) % MOD
for k in range(1, n + 1):
    total = 0
    for m in range(k, n + 1):
        total += c[n][m] * bosques[m] % MOD * ciclos[m][k]
    print(total % MOD)
