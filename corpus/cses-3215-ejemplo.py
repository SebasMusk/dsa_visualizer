"""---
titulo: Dónde está la pelota después de k rebotes y pasos
problema: https://cses.fi/problemset/task/3215
original: Bouncing Ball Steps
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  3
  4 6 5
  4 6 17
  3 3 9
salida: |
  2 6 2
  2 4 7
  2 2 4
---"""
# De arriba abajo y de lado, la pelota va y viene por separado: la fila se repite cada 2(n - 1) pasos, y la columna cada 2(m - 1). Cambia de dirección cada vez que llega a un borde; si
# llega a los dos a la vez, en una esquina, se cuenta una sola vez.
from math import gcd


def donde(k, largo):
    k %= 2 * largo
    return k if k <= largo else 2 * largo - k


t = int(input())
for _ in range(t):
    n, m, k = map(int, input().split())
    a, b = n - 1, m - 1
    juntos = a * b // gcd(a, b)
    cambios = k // a + k // b - k // juntos
    print(donde(k, a) + 1, donde(k, b) + 1, cambios)
