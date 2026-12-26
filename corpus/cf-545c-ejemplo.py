"""---
titulo: Talar árboles sin que se pisen
problema: https://codeforces.com/problemset/problem/545/C
original: Woodcutters
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  arbol: lista  # 2d dos_indices fija parejas seguidos tuple_list
entrada: |
  6
  1 2
  4 3
  6 5
  9 2
  12 1
  17 4
salida: |
  4
---"""
# Hacia la izquierda siempre que quepa, que no le quita sitio a ninguno de los que quedan. Si no, hacia la
# derecha: como mucho estropea uno, y ya se ha ganado este.
n = int(input())
arbol = [tuple(map(int, input().split())) for _ in range(n)]       # (dónde está, cuánto mide)
ocupado = -10**10                           # hasta dónde llega lo que ya está en el suelo
caen = 0
for i in range(n):
    x, h = arbol[i]
    if x - h > ocupado:
        caen += 1
        ocupado = x
    elif i == n - 1 or x + h < arbol[i + 1][0]:
        caen += 1
        ocupado = x + h
    else:
        ocupado = x
print(caen)
