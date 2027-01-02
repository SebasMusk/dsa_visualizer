"""---
titulo: Cortar una cinta en el mayor número de trozos
problema: https://codeforces.com/problemset/problem/189/A
original: Cut Ribbon
tema: dp
nivel: 1
autor: ejemplo
vistas:
  largos: lista  # 1d fija list
  mejor: lista  # 1d list
entrada: |
  11 5 3 4
salida: |
  3
---"""
# mejor[x]: en cuántos trozos se corta una cinta de largo x, o -1 si no sale justa.
n, *largos = map(int, input().split())
mejor = [-1] * (n + 1)
mejor[0] = 0
for x in range(1, n + 1):
    for l in largos:
        if l <= x and mejor[x - l] != -1:
            mejor[x] = max(mejor[x], mejor[x - l] + 1)
print(mejor[n])
