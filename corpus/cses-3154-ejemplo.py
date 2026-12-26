"""---
titulo: Un sistema de ecuaciones, módulo un primo
problema: https://cses.fi/problemset/task/3154
original: System of Linear Equations
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: rejilla  # 2d dos_indices entre_si intercambia list recorre_fila
  manda: lista  # 1d crece list
  res: lista  # 1d list
entrada: |
  3 3
  1 2 1 8
  1 1 0 3
  2 3 1 11
salida: |
  1000000005 5 0
---"""
# Eliminación de Gauss. En cada columna se busca una fila que tenga algo, se deja en 1 y se usa para poner
# a cero esa columna en las demás. Si al final alguna fila dice 0 = algo, no hay solución; las incógnitas
# que sobran valen 0.
def resuelve():
    manda = []                              # en la fila i, qué incógnita está despejada
    for c in range(m):
        f = p = len(manda)
        while p < n and a[p][c] == 0:
            p += 1
        if p >= n:
            continue
        a[f], a[p] = a[p], a[f]
        q = pow(a[f][c], MOD - 2, MOD)
        a[f] = [x * q % MOD for x in a[f]]
        for i in range(n):
            if i == f or a[i][c] == 0:
                continue
            z = a[i][c]
            for j in range(m + 1):
                a[i][j] = (a[i][j] - z * a[f][j]) % MOD
        manda.append(c)
    if any(a[i][m] for i in range(len(manda), n)):
        return [-1]
    res = [0] * m
    for i in range(len(manda)):
        res[manda[i]] = a[i][m]
    return res


MOD = 10**9 + 7
n, m = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
print(*resuelve())
