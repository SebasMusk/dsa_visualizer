"""---
titulo: Dos caballos que no se atacan
problema: https://cses.fi/problemset/task/1072
original: Two Knights
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  8
salida: |
  0
  6
  28
  96
  252
  550
  1056
  1848
---"""
# De todas las parejas de casillas se quitan las que se atacan: en cada rectángulo de 2 × 3 o de 3 × 2 hay dos.
n = int(input())
for k in range(1, n + 1):
    casillas = k * k
    parejas = casillas * (casillas - 1) // 2
    ataques = 4 * (k - 1) * (k - 2)
    print(parejas - ataques)
