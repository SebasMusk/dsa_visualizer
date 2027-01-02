"""---
titulo: Probabilidad de que n dados sumen entre a y b
problema: https://cses.fi/problemset/task/1725
original: Dice Probability
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  p: lista  # 1d list no_enteros
  nuevo: lista  # 1d cuenta list no_enteros
entrada: |
  2 9 10
salida: |
  0.194444
---"""
# p[s]: probabilidad de llevar s. Cada dado reparte la de cada suma entre las seis siguientes.
n, a, b = map(int, input().split())
p = [1.0]
for dado in range(n):
    nuevo = [0.0] * (len(p) + 6)
    for s in range(len(p)):
        for cara in range(1, 7):
            nuevo[s + cara] += p[s] / 6
    p = nuevo
print(f"{sum(p[a:b + 1]):.6f}")
