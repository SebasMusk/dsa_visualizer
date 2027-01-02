"""---
titulo: Todos los palos igual de largos
problema: https://cses.fi/problemset/task/1074
original: Stick Lengths
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  p: lista  # 1d fija list
entrada: |
  5
  2 3 1 5 2
salida: |
  5
---"""
# El que menos cuesta alcanzar es el del medio: moverse de la mediana aleja de la mitad o más.
n = int(input())
p = sorted(map(int, input().split()))
medio = p[n // 2]
coste = 0
for x in p:
    coste += abs(x - medio)
print(coste)
