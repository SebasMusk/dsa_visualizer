"""---
titulo: Permutaciones sin vecinos consecutivos
problema: https://cses.fi/problemset/task/1075
original: Counting Permutations
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
entrada: |
  6
salida: |
  90
---"""
# Se pegan a la fuerza algunos consecutivos y se quita lo contado de más. Con los n partidos en b bloques seguidos, los bloques se ordenan de b! maneras, y los que tienen dos o más
# se pueden escribir en los dos sentidos.
MOD = 10**9 + 7
n = int(input())
c = [[1] + [0] * n for _ in range(n + 1)]       # números combinatorios
for i in range(1, n + 1):
    for j in range(1, i + 1):
        c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD
total = 0
orden = 1                                       # b!
for b in range(1, n + 1):
    orden = orden * b % MOD
    bloques = 1 if b == n else 0
    for largos in range(1, min(b, n - b) + 1):  # cuántos tienen dos o más
        bloques += c[b][largos] * c[n - b - 1][largos - 1] * 2**largos
    total += (-1) ** (n - b) * orden * bloques
print(total % MOD)
