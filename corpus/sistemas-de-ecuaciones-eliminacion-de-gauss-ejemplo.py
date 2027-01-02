"""---
titulo: Sistemas de ecuaciones: eliminación de Gauss
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: rejilla  # 2d dos_indices entre_si intercambia list recorre_fila
  donde: lista  # 1d list
entrada: |
  3 3
  2 1 1 4
  1 3 2 5
  1 0 2 6
salida: |
  4 2 1
---"""
# Con cada columna se busca una fila que la tenga (el pivote), se deja a 1 y se borra de todas las demás.
# Aquí módulo 7; en el juez, 10^9 + 7.
def resuelve():
    donde = [-1] * m                        # en qué fila está el pivote de cada columna
    f = 0
    for c in range(m):
        p = f
        while p < n and a[p][c] == 0:
            p += 1
        if p == n:
            continue
        a[f], a[p] = a[p], a[f]
        inv = pow(a[f][c], MOD - 2, MOD)
        a[f] = [x * inv % MOD for x in a[f]]
        for i in range(n):
            if i == f or a[i][c] == 0:
                continue
            quita = a[i][c]
            for j in range(c, m + 1):
                a[i][j] = (a[i][j] - quita * a[f][j]) % MOD
        donde[c] = f
        f += 1
    for i in range(f, n):
        if a[i][m] != 0:                    # 0 = algo que no es 0: no tiene solución
            return [-1]
    return [0 if donde[c] == -1 else a[donde[c]][m] for c in range(m)]


MOD = 7
n, m = map(int, input().split())
a = [[int(x) % MOD for x in input().split()] for _ in range(n)]
print(*resuelve())
