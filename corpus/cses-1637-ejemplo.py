"""---
titulo: Quitar cifras hasta llegar a cero
problema: https://cses.fi/problemset/task/1637
original: Removing Digits
tema: dp
nivel: 1
autor: ejemplo
vistas:
  pasos: lista  # 1d list
entrada: |
  27
salida: |
  5
---"""
# Desde x se puede bajar a x menos cualquiera de sus cifras.
n = int(input())
pasos = [0] * (n + 1)
for x in range(1, n + 1):
    mejor = x
    for c in str(x):
        if c != "0":
            mejor = min(mejor, pasos[x - int(c)] + 1)
    pasos[x] = mejor
print(pasos[n])
