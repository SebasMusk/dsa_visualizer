"""---
titulo: Sin vecinos seguidos
problema: https://cses.fi/problemset/task/1070
original: Permutations
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  p: lista  # 1d crece list
entrada: |
  7
salida: |
  2 4 6 1 3 5 7
---"""
# Primero los pares y luego los impares: solo se tocan números que se llevan 2, salvo en la unión.
n = int(input())
if n == 2 or n == 3:
    print("NO SOLUTION")
else:
    p = []
    for x in range(2, n + 1, 2):
        p.append(x)
    for x in range(1, n + 1, 2):
        p.append(x)
    print(*p)
