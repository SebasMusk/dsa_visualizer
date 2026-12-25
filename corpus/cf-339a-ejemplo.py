"""---
titulo: Reordenar una suma
problema: https://codeforces.com/problemset/problem/339/A
original: Helpful Maths
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  suma: lista  # 1d list no_enteros ordena
entrada: |
  3+2+1+3+1+2
salida: |
  1+1+2+2+3+3
---"""
# De memoria se suma mejor de menor a mayor: se separan los números, se ordenan y se vuelven a unir.
suma = input().split("+")
suma.sort()
print("+".join(suma))
