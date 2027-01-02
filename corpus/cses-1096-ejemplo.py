"""---
titulo: Tiradas de un dado que suman n, con n enorme
problema: https://cses.fi/problemset/task/1096
original: Throwing Dice
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  res: rejilla  # 2d dos_indices list
  paso: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
entrada: |
  5
salida: |
  16
---"""
# f(n) = f(n-1) + … + f(n-6). Con las seis últimas en un vector, avanzar una es multiplicar por una
# matriz, y avanzar 10^18, por una potencia suya: cuadrado tras cuadrado.
MOD = 10**9 + 7


def por(a, b):
    c = [[0] * 6 for _ in range(6)]
    for i in range(6):
        for k in range(6):
            if a[i][k] == 0:                # al principio casi todo son ceros
                continue
            for j in range(6):
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD
    return c


n = int(input())
res = [[0] * 6 for _ in range(6)]
paso = [[0] * 6 for _ in range(6)]
for i in range(6):
    res[i][i] = 1
    paso[0][i] = 1                          # la nueva es la suma de las seis
    if i > 0:
        paso[i][i - 1] = 1                  # y las demás se corren un sitio
while n > 0:
    if n & 1:
        res = por(res, paso)
    paso = por(paso, paso)
    n >>= 1
print(res[0][0])
