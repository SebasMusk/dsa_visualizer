"""---
titulo: El XOR más grande de un subconjunto
problema: https://cses.fi/problemset/task/3191
original: Maximum Xor Subset
tema: bits
nivel: 3
autor: ejemplo
vistas:
  base: lista  # 1d list
entrada: |
  4
  9 5 12 6
salida: |
  15
---"""
# Base: para cada bit, un número cuyo bit más alto es ese. Con ellos se forman todos los XOR posibles.
n = int(input())
base = [0] * 30
for x in map(int, input().split()):
    for b in range(29, -1, -1):
        if not x >> b & 1:
            continue
        if base[b] == 0:
            base[b] = x
        x ^= base[b]                        # le quita ese bit; si acaba en 0, ya se podía formar
mejor = 0
for b in range(29, -1, -1):
    mejor = max(mejor, mejor ^ base[b])
print(mejor)
