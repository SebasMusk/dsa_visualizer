"""---
titulo: Fibonacci gigante: potencias de matrices
problema: https://cses.fi/problemset/task/1722
original: Fibonacci Numbers
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  r: rejilla  # 2d dos_indices list parejas
  base: rejilla  # 2d dos_indices list parejas
  c: rejilla  # 2d dos_indices list parejas
entrada: |
  10
salida: |
  55
---"""
# [[1, 1], [1, 0]]^n tiene a fib(n) en una esquina. La potencia, como con números: mirando n en binario.
MOD = 10**9 + 7


def por(a, b):
    c = [[0, 0], [0, 0]]
    for i in range(2):
        for j in range(2):
            for k in range(2):
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD
    return c


n = int(input())
r = [[1, 0], [0, 1]]
base = [[1, 1], [1, 0]]
while n > 0:
    if n % 2 == 1:
        r = por(r, base)
    base = por(base, base)
    n //= 2
print(r[0][1])
