"""---
titulo: El caballo que pisa todas las casillas
problema: https://cses.fi/problemset/task/1689
original: Knight's Tour
tema: completa
nivel: 3
autor: ejemplo
vistas:
  SALTOS: oculta  # 2d desplaza fija parejas tuple_list
  tablero: rejilla  # 2d dos_indices list
  libres: lista  # 2d crece parejas set
  sigue: lista  # 2d ordena parejas tuple_list
entrada: |
  1 1
salida: |
  1 20 9 14 3
  10 15 2 19 24
  21 8 23 4 13
  16 11 6 25 18
  7 22 17 12 5
---"""
# Vuelta atrás, eligiendo primero la casilla desde la que quedan menos saltos (regla de Warnsdorff): las difíciles, cuanto
# antes. Con eso casi nunca hay que volver atrás.
N = 5                                           # en el juez, 8
SALTOS = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
tablero = [[0] * N for _ in range(N)]
libres = {(f, c) for f in range(N) for c in range(N)}


def va(f, c, k):
    tablero[f][c] = k
    libres.discard((f, c))
    if k == N * N:
        return True
    sigue = [(f + a, c + b) for a, b in SALTOS if (f + a, c + b) in libres]
    sigue.sort(key=lambda p: sum((p[0] + a, p[1] + b) in libres for a, b in SALTOS))
    for nf, nc in sigue:
        if va(nf, nc, k + 1):
            return True
    tablero[f][c] = 0
    libres.add((f, c))
    return False


x, y = map(int, input().split())
va(y - 1, x - 1, 1)
for fila in tablero:
    print(*fila)
