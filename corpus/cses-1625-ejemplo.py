"""---
titulo: Caminos que pasan por todas las casillas
problema: https://cses.fi/problemset/task/1625
original: Grid Path Description
tema: completa
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  visto: rejilla  # 2d dos_indices list
entrada: |
  ?D????U??D?????
salida: |
  2
---"""
# Se prueban todos los caminos, pero se deja uno en cuanto no tiene arreglo: si se llega al final antes de
# tiempo, o si arriba y abajo está cerrado y a los dos lados abierto, porque una de las dos partes se
# queda sin visitar.
def libre(f, c):
    return 0 <= f < N and 0 <= c < N and not visto[f][c]


def va(f, c, k):
    global caminos
    if f == N - 1 and c == 0:
        caminos += k == N * N - 1
        return
    if k == N * N - 1:
        return
    arriba, abajo, izq, der = libre(f - 1, c), libre(f + 1, c), libre(f, c - 1), libre(f, c + 1)
    if arriba and abajo and not izq and not der:
        return
    if izq and der and not arriba and not abajo:
        return
    visto[f][c] = True
    if arriba and s[k] in "?U":
        va(f - 1, c, k + 1)
    if abajo and s[k] in "?D":
        va(f + 1, c, k + 1)
    if izq and s[k] in "?L":
        va(f, c - 1, k + 1)
    if der and s[k] in "?R":
        va(f, c + 1, k + 1)
    visto[f][c] = False


s = input()                                 # en el juez son 48 letras: un tablero de 7 × 7
N = round((len(s) + 1) ** 0.5)
visto = [[False] * N for _ in range(N)]
caminos = 0
va(0, 0, 0)
print(caminos)
