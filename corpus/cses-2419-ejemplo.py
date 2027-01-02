"""---
titulo: La punta de una pirámide de xor
problema: https://cses.fi/problemset/task/2419
original: Xor Pyramid Peak
tema: bits
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d fija list
entrada: |
  6
  3 7 1 4 9 2
salida: |
  15
---"""
# El de la posición i llega a la punta por tantos caminos como dice el número combinatorio C(n-1, i). Si son pares se anula. Y es impar justo cuando los
# bits de i están todos en n - 1 (Lucas).
n = int(input())
v = list(map(int, input().split()))
punta = 0
for i in range(n):
    if i & (n - 1) == i:
        punta ^= v[i]
print(punta)
