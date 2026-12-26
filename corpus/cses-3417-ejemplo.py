"""---
titulo: Cuadrados con el borde de una sola letra
problema: https://cses.fi/problemset/task/3417
original: Border Subgrid Count I
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list seguidos textos
  arriba: rejilla  # 2d cuenta dos_indices list
  izq: rejilla  # 2d cuenta dos_indices list
  abajo: rejilla  # 2d cuenta dos_indices list seguidos
  der: rejilla  # 2d cuenta dos_indices list
  cuantos: lista  # 1d cuenta list
  t: fenwick  # 1d cuenta list lowbit1
  dejan: cubetas  # 2d_desigual fila_crece list recorre_fila
entrada: |
  3 2
  AAA
  ABA
  AAA
salida: |
  9
  1
---"""
# En una diagonal, un cuadrado es una pareja de casillas: su primera esquina y su última. La primera llega
# hacia la derecha y hacia abajo hasta un sitio; la última, hacia la izquierda y arriba hasta otro. Se
# avanza por la diagonal con un Fenwick de las primeras que aún llegan.
def pon(p, x):
    p += 1
    while p <= largo:
        t[p] += x
        p += p & -p


def hasta(p):
    s = 0
    while p > 0:
        s += t[p]
        p -= p & -p
    return s


n, k = map(int, input().split())
g = [input() for _ in range(n)]
arriba = [[1] * n for _ in range(n)]        # cuántas iguales seguidas hay hacia cada lado
izq = [[1] * n for _ in range(n)]
abajo = [[1] * n for _ in range(n)]
der = [[1] * n for _ in range(n)]
for i in range(n):
    for j in range(n):
        if i > 0 and g[i - 1][j] == g[i][j]:
            arriba[i][j] += arriba[i - 1][j]
        if j > 0 and g[i][j - 1] == g[i][j]:
            izq[i][j] += izq[i][j - 1]
for i in range(n - 1, -1, -1):
    for j in range(n - 1, -1, -1):
        if i + 1 < n and g[i + 1][j] == g[i][j]:
            abajo[i][j] += abajo[i + 1][j]
        if j + 1 < n and g[i][j + 1] == g[i][j]:
            der[i][j] += der[i][j + 1]
cuantos = [0] * k
for d in range(1 - n, n):                   # las casillas (i, i + d)
    i0, largo = max(0, -d), n - abs(d)
    t = [0] * (largo + 1)
    dejan = [[] for _ in range(largo + 1)]  # las primeras esquinas que ya no llegan a la casilla q
    for q in range(largo):
        i, j = i0 + q, i0 + q + d
        for p in dejan[q]:
            pon(p, -1)
        pon(q, 1)
        dejan[q + min(abajo[i][j], der[i][j])].append(q)
        lado = min(arriba[i][j], izq[i][j])
        cuantos[ord(g[i][j]) - ord("A")] += hasta(q + 1) - hasta(q - lado + 1)
print(*cuantos, sep="\n")
