"""---
titulo: Quién pasa a la siguiente ronda
problema: https://codeforces.com/problemset/problem/158/A
original: Next Round
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  8 4
  10 9 9 7 7 7 5 0
salida: |
  6
---"""
# Vienen de mayor a menor nota. Pasa quien llega a la nota del que va en la posición k, si no es un cero.
n, k = map(int, input().split())
a = list(map(int, input().split()))
pasan = 0
for x in a:
    if x > 0 and x >= a[k - 1]:
        pasan += 1
print(pasan)
