"""---
titulo: El Nim de la escalera
problema: https://cses.fi/problemset/task/1099
original: Stair Game
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  monedas: lista  # 1d list
entrada: |
  2
  5
  0 2 1 3 4
  4
  5 3 2 3
salida: |
  first
  second
---"""
# Cada jugada baja monedas un escalón. Solo cuentan los escalones impares: lo que se baja de uno par
# lo puede volver a bajar el otro, y todo queda como estaba. Es un Nim con esos montones.
for _ in range(int(input())):
    n = int(input())
    monedas = list(map(int, input().split()))
    x = 0
    for i in range(1, n, 2):
        x ^= monedas[i]
    print("first" if x else "second")
