"""---
titulo: Algoritmo raro: 3n + 1
problema: https://cses.fi/problemset/task/1068
original: Weird Algorithm
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  pasos: lista  # 1d crece list
entrada: |
  6
salida: |
  6 3 10 5 16 8 4 2 1
---"""
# Si n es par se divide entre 2, y si es impar se cambia por 3n + 1, hasta llegar a 1.
n = int(input())
pasos = [n]
while n != 1:
    if n % 2 == 0:
        n //= 2
    else:
        n = 3 * n + 1
    pasos.append(n)
print(*pasos)
