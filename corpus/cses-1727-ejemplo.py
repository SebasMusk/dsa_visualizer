"""---
titulo: El mayor de n caramelos, de media
problema: https://cses.fi/problemset/task/1727
original: Candy Lottery
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  2 6
salida: |
  4.472222
---"""
# P(máximo ≤ x) = (x / k)^n, porque todos tienen que serlo. Restando dos seguidas sale P(máximo = x).
n, k = map(int, input().split())
media = 0
for x in range(1, k + 1):
    hasta, antes = (x / k) ** n, ((x - 1) / k) ** n
    p = hasta - antes
    media += x * p
print(f"{media:.6f}")
