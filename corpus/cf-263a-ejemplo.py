"""---
titulo: Llevar el uno al centro
problema: https://codeforces.com/problemset/problem/263/A
original: Beautiful Matrix
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  a: rejilla  # 2d dos_indices fija list
entrada: |
  0 0 0 0 0
  0 0 0 0 1
  0 0 0 0 0
  0 0 0 0 0
  0 0 0 0 0
salida: |
  3
---"""
# Cada cambio de dos filas o de dos columnas vecinas acerca el uno un paso. Basta con ver dónde está y
# cuánto le falta en cada dirección.
a = [list(map(int, input().split())) for _ in range(5)]
pasos = 0
for f in range(5):
    for c in range(5):
        if a[f][c] == 1:
            pasos = abs(f - 2) + abs(c - 2)
print(pasos)
