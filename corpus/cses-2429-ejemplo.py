"""---
titulo: Completar un tablero con una A y una B por fila y columna
problema: https://cses.fi/problemset/task/2429
original: Grid Completion
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  fila: rejilla  # 2d dos_indices list
  col: rejilla  # 2d dos_indices list
  faltan: lista  # 1d list
  choca: lista  # 1d cuenta list
  fact: lista  # 1d list
  c: rejilla  # 2d dos_indices list
entrada: |
  4
  .A..
  ....
  B..A
  ....
salida: |
  6
---"""
# Poner las A que faltan es una permutación, y las B, otra. Lo que sale mal son choques: una A donde ya
# había una B, una B donde había una A, o las dos nuevas en la misma casilla. Se restan las que tienen un
# choque seguro, se suman las de dos…
MOD = 10**9 + 7
n = int(input())
g = [input() for _ in range(n)]
fila = [[False] * n for _ in range(2)]          # ¿tiene ya su A? ¿y su B?
col = [[False] * n for _ in range(2)]
faltan = [n, n]
for i in range(n):
    for j in range(n):
        if g[i][j] != ".":
            c = "AB".index(g[i][j])
            fila[c][i] = col[c][j] = True
            faltan[c] -= 1
choca = [0, 0]                                  # casillas con la otra letra donde esta aún podría caer
for i in range(n):
    for j in range(n):
        if g[i][j] != ".":
            otra = "BA".index(g[i][j])
            if not fila[otra][i] and not col[otra][j]:
                choca[otra] += 1
filas = sum(not fila[0][i] and not fila[1][i] for i in range(n))        # sin ninguna de las dos
cols = sum(not col[0][j] and not col[1][j] for j in range(n))
fact = [1] * (n + 1)
for i in range(1, n + 1):
    fact[i] = fact[i - 1] * i % MOD
c = [[1] + [0] * n for _ in range(n + 1)]
for i in range(1, n + 1):
    for j in range(1, i + 1):
        c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD
total = 0
for k in range(min(filas, cols) + 1):           # k casillas en las que caen las dos nuevas
    maneras = c[filas][k] * c[cols][k] * fact[k] % MOD
    for letra in 0, 1:
        s = 0
        for i in range(min(choca[letra], faltan[letra] - k) + 1):
            s += (-1) ** i * c[choca[letra]][i] * fact[faltan[letra] - i - k]
        maneras = maneras * s % MOD
    total += (-1) ** k * maneras
print(total % MOD)
