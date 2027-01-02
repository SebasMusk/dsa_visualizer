"""---
titulo: Vecinos iguales en cada tramo
problema: https://codeforces.com/problemset/problem/313/B
original: Ilya and Queries
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  s: texto  # fija str texto
  iguales: lista  # 1d list
entrada: |
  ..##.###
  3
  1 4
  3 8
  5 6
salida: |
  2
  3
  0
---"""
# iguales[i]: cuántos de los i primeros son como el siguiente. Con eso, lo que hay entre l y r es una
# resta.
s = input()
n = len(s)
iguales = [0] * n
for i in range(1, n):
    iguales[i] = iguales[i - 1] + (s[i - 1] == s[i])
for _ in range(int(input())):
    l, r = map(int, input().split())
    print(iguales[r - 1] - iguales[l - 1])
