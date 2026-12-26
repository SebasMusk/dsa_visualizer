"""---
titulo: Casillas que se quedan vacías cuando todos se mueven
problema: https://cses.fi/problemset/task/1726
original: Moving Robots
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  vacia: rejilla  # 2d dos_indices list
  p: rejilla  # 2d dos_indices list
  sig: rejilla  # 2d cuenta dos_indices list
  va: lista  # 2d crece parejas tuple_list
  fila: lista  # 1d list no_enteros
entrada: |
  1
salida: |
  2.725309
---"""
# Cada robot se mueve por su cuenta, así que la probabilidad de que una casilla quede vacía es el producto
# de que no esté cada uno. Y la media de casillas vacías es la suma de esas probabilidades.
N = 3                                           # en el juez, 8
k = int(input())
vacia = [[1.0] * N for _ in range(N)]
for s in range(N * N):                          # el robot que empieza en la casilla s
    p = [[0.0] * N for _ in range(N)]
    p[s // N][s % N] = 1.0
    for _ in range(k):
        sig = [[0.0] * N for _ in range(N)]
        for f in range(N):
            for c in range(N):
                if p[f][c] == 0:
                    continue
                va = []
                for df, dc in (0, 1), (1, 0), (0, -1), (-1, 0):
                    nf, nc = f + df, c + dc
                    if 0 <= nf < N and 0 <= nc < N:
                        va.append((nf, nc))
                for nf, nc in va:
                    sig[nf][nc] += p[f][c] / len(va)
        p = sig
    for f in range(N):
        for c in range(N):
            vacia[f][c] *= 1 - p[f][c]
total = sum(sum(fila) for fila in vacia)
print(f"{total:.6f}")
