"""---
titulo: Llenar el tablero de piezas en L
problema: https://cses.fi/problemset/task/2423
original: Filling Trominos
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # 2d dos_indices list
  casillas: lista  # 2d parejas tuple_list
  cerca: lista  # 1d crece no_enteros set
entrada: |
  2
  4 3
  2 5
salida: |
  YES
  AAB
  ABB
  CCA
  CAA
  NO
---"""
# Dos piezas hacen un bloque de 2 × 3, y con esos se llena casi todo. Si los dos lados son impares hace
# falta además un trozo de 9 × 5, que se busca probando. No se puede si no es múltiplo de 3, si un lado
# mide 1, o en 3 × impar.
def pon(casillas):                              # una pieza, con la primera letra que no tenga ninguna vecina
    cerca = set()
    for f, c in casillas:
        for a, b in (f + 1, c), (f - 1, c), (f, c + 1), (f, c - 1):
            if 0 <= a < n and 0 <= b < m:
                cerca.add(g[a][b])
    letra = next(x for x in "ABCDEFGHIJKLM" if x not in cerca)
    for f, c in casillas:
        g[f][c] = letra


def bloques(f0, c0, alto, ancho):               # de 2 × 3 si el alto es par y el ancho múltiplo de 3; si no, de 3 × 2
    tumbado = alto % 2 == 0 and ancho % 3 == 0
    for f in range(f0, f0 + alto, 2 if tumbado else 3):
        for c in range(c0, c0 + ancho, 3 if tumbado else 2):
            pon([(f, c), (f + 1, c), (f, c + 1)])
            if tumbado:
                pon([(f + 1, c + 1), (f, c + 2), (f + 1, c + 2)])
            else:
                pon([(f + 1, c + 1), (f + 2, c), (f + 2, c + 1)])


def busca(hecho, k):                            # el trozo de 9 × 5, casilla a casilla
    while k < 45 and hecho[k // 5][k % 5]:
        k += 1
    if k == 45:
        return True
    f, c = k // 5, k % 5
    for a, b, x, y in (0, 1, 1, 0), (0, 1, 1, 1), (1, 0, 1, 1), (1, 0, 1, -1):
        pieza = [(f, c), (f + a, c + b), (f + x, c + y)]
        if any(p >= 9 or not 0 <= q < 5 or hecho[p][q] for p, q in pieza):
            continue
        for p, q in pieza:
            hecho[p][q] = True
        if busca(hecho, k):
            pon(pieza)
            return True
        for p, q in pieza:
            hecho[p][q] = False
    return False


for _ in range(int(input())):
    n, m = map(int, input().split())
    gira = n % 3 != 0                           # que el alto sea el múltiplo de 3
    if gira:
        n, m = m, n
    if m == 3 and n % 2 == 1:                   # 9 × 3 no, y 3 × 9 tampoco
        n, m, gira = m, n, not gira
    if n % 3 != 0 or m == 1 or (n == 3 and m % 2 == 1):
        print("NO")
        continue
    g = [["."] * m for _ in range(n)]
    f0 = 0
    if n % 2 == 1 and m % 2 == 1:
        busca([[False] * 5 for _ in range(9)], 0)
        bloques(0, 5, 9, m - 5)
        f0 = 9
    if m % 2 == 1:
        bloques(f0, 0, n - f0, 3)
        bloques(f0, 3, n - f0, m - 3)
    else:
        bloques(0, 0, n, m)
    print("YES")
    for fila in zip(*g) if gira else g:
        print("".join(fila))
