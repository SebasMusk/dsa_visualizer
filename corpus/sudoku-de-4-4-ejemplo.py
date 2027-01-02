"""---
titulo: Sudoku de 4 × 4
tema: completa
nivel: 2
autor: ejemplo
vistas:
  t: rejilla  # 2d dos_indices list
entrada: |
  0 0 3 0
  3 0 0 2
  0 3 0 0
  4 0 0 3
salida: |
  1 2 3 4
  3 4 1 2
  2 3 4 1
  4 1 2 3
---"""
# Se rellena casilla a casilla. Si en una no cabe nada, la culpa es de una anterior: se vuelve atrás.
def cabe(f, c, x):
    for k in range(4):
        if t[f][k] == x or t[k][c] == x:
            return False
        if t[f // 2 * 2 + k // 2][c // 2 * 2 + k % 2] == x:
            return False
    return True


def resuelve(casilla):
    if casilla == 16:
        return True
    f, c = casilla // 4, casilla % 4
    if t[f][c] != 0:
        return resuelve(casilla + 1)
    for x in range(1, 5):
        if not cabe(f, c, x):
            continue
        t[f][c] = x
        if resuelve(casilla + 1):
            return True
        t[f][c] = 0
    return False


t = [list(map(int, input().split())) for _ in range(4)]
resuelve(0)
for fila in t:
    print(*fila)
