"""---
titulo: Quitar una moneda de cada montón que se quiera
problema: https://cses.fi/problemset/task/2208
original: Another Game
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  montones: lista  # 1d list
entrada: |
  2
  3
  2 5 4
  2
  6 2
salida: |
  first
  second
---"""
# Si todos los montones son pares, se haga lo que se haga queda alguno impar, y el otro lo arregla
# quitando una de cada impar. Así que gana el primero si hay alguno impar: puede dejarlos todos pares.
for _ in range(int(input())):
    n = int(input())
    montones = list(map(int, input().split()))
    print("first" if any(x % 2 == 1 for x in montones) else "second")
