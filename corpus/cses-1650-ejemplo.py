"""---
titulo: XOR de un tramo
problema: https://cses.fi/problemset/task/1650
original: Range Xor Queries
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  pre: lista  # 1d list seguidos
entrada: |
  8 3
  3 2 4 5 1 1 5 3
  2 4
  5 6
  1 8
salida: |
  3
  0
  6
---"""
# El XOR se deshace a sí mismo: el de a…b es el de los b primeros con el de los a - 1 primeros.
n, q = map(int, input().split())
x = list(map(int, input().split()))
pre = [0] * (n + 1)
for i in range(n):
    pre[i + 1] = pre[i] ^ x[i]
for _ in range(q):
    a, b = map(int, input().split())
    print(pre[b] ^ pre[a - 1])
