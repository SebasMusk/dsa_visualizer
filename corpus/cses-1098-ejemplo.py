"""---
titulo: Nim quitando como mucho tres
problema: https://cses.fi/problemset/task/1098
original: Nim Game II
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  montones: lista  # 1d list
  grundy: lista  # 1d list
entrada: |
  2
  3
  5 7 5
  2
  4 8
salida: |
  first
  second
---"""
# Si solo se pueden quitar 1, 2 o 3, de cada montón importa su resto al dividir por 4: es el valor de Grundy.
for _ in range(int(input())):
    input()
    montones = list(map(int, input().split()))
    grundy = [m % 4 for m in montones]
    x = 0
    for g in grundy:
        x ^= g
    print("first" if x else "second")
