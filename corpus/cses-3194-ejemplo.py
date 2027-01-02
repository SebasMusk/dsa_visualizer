"""---
titulo: El borde izquierdo de una pirámide de xor
problema: https://cses.fi/problemset/task/3194
original: Xor Pyramid Diagonal
tema: bits
nivel: 3
autor: ejemplo
vistas:
  v: lista  # 1d list
entrada: |
  6
  3 7 1 4 9 2
salida: |
  3 4 2 1 10 15
---"""
# El primero de la fila r es el xor de los v[i] con los bits de i dentro de los de r. Es una suma sobre
# subconjuntos: bit a bit, a los que lo tienen se les añade lo del que es igual pero sin él.
n = int(input())
v = list(map(int, input().split()))
bit = 1
while bit < n:
    for r in range(n):
        if r & bit:
            v[r] ^= v[r ^ bit]
    bit *= 2
print(*v)
