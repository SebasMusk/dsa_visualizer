"""---
titulo: Cuántas pasadas necesita la burbuja
problema: https://cses.fi/problemset/task/3151
original: Bubble Sort Rounds I
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  orden: lista  # 1d fija list
entrada: |
  7
  5 3 8 3 6 9 4
salida: |
  4
---"""
# En cada pasada, un número retrocede como mucho un sitio: cada mayor que tenga delante lo adelanta de uno en uno. Hacen falta tantas como lo que tenga que retroceder el que más.
n = int(input())
x = list(map(int, input().split()))
orden = sorted(range(n), key=lambda i: x[i])    # de qué sitio viene cada uno; los iguales no se cruzan
pasadas = 0
for sitio in range(n):
    pasadas = max(pasadas, orden[sitio] - sitio)
print(pasadas)
