"""---
titulo: Una matriz en espiral
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  m: rejilla  # 2d dos_indices list
entrada: |
  5
salida: |
  1 2 3 4 5
  16 17 18 19 6
  15 24 25 20 7
  14 23 22 21 8
  13 12 11 10 9
---"""
# Se va dando la vuelta por el borde, y el borde se encoge después de cada lado.
n = int(input())
m = [[0] * n for _ in range(n)]
arriba, abajo, izq, der, k = 0, n - 1, 0, n - 1, 1
while arriba <= abajo and izq <= der:
    for j in range(izq, der + 1):
        m[arriba][j] = k
        k += 1
    arriba += 1
    for i in range(arriba, abajo + 1):
        m[i][der] = k
        k += 1
    der -= 1
    if arriba <= abajo:
        for j in range(der, izq - 1, -1):
            m[abajo][j] = k
            k += 1
        abajo -= 1
    if izq <= der:
        for i in range(abajo, arriba - 1, -1):
            m[i][izq] = k
            k += 1
        izq += 1
for fila in m:
    print(*fila)
