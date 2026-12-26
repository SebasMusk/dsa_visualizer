"""---
titulo: Recoger los números en orden
problema: https://cses.fi/problemset/task/2216
original: Collecting Numbers
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  donde: lista  # 1d list
entrada: |
  6
  4 2 1 5 3 6
salida: |
  3
---"""
# Hace falta otra vuelta cada vez que el siguiente número está a la izquierda del anterior.
n = int(input())
donde = [0] * (n + 1)
for i, x in enumerate(map(int, input().split())):
    donde[x] = i
vueltas = 1
for x in range(2, n + 1):
    if donde[x] < donde[x - 1]:
        vueltas += 1
print(vueltas)
