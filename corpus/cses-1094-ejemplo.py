"""---
titulo: Que no baje nunca
problema: https://cses.fi/problemset/task/1094
original: Increasing Array
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d list ordena_a_mano
entrada: |
  7
  3 2 5 1 7 6 7
salida: |
  6
---"""
# Cada número tiene que ser al menos como el anterior: se le suma justo lo que le falta.
n = int(input())
a = list(map(int, input().split()))
pasos = 0
for i in range(1, n):
    if a[i] < a[i - 1]:
        pasos += a[i - 1] - a[i]
        a[i] = a[i - 1]
print(pasos)
