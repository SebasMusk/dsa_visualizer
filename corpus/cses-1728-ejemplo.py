"""---
titulo: Cuántas inversiones se esperan
problema: https://cses.fi/problemset/task/1728
original: Inversion Probability
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  r: lista  # 1d fija list
entrada: |
  3
  4 2 6
salida: |
  0.958333
---"""
# La media de una suma es la suma de las medias: se mira cada pareja por separado. Para a en 1..x y b en 1..y, se cuentan los casos en
# que a > b y se dividen entre todos.
from fractions import Fraction

n = int(input())
r = list(map(int, input().split()))
total = Fraction(0)
for j in range(n):
    for i in range(j):
        ganan = sum(min(a - 1, r[j]) for a in range(1, r[i] + 1))
        total += Fraction(ganan, r[i] * r[j])
print(f"{float(total):.6f}")
