"""---
titulo: Casi primos: justo dos primos distintos
problema: https://codeforces.com/problemset/problem/26/A
original: Almost Prime
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  primos: lista  # 1d cuenta list
entrada: |
  24
salida: |
  10
---"""
# Como la criba, pero en vez de tachar, cada primo suma 1 a sus múltiplos: queda cuántos primos dividen a
# cada número.
n = int(input())
primos = [0] * (n + 1)
for p in range(2, n + 1):
    if primos[p] == 0:
        for m in range(p, n + 1, p):
            primos[m] += 1
print(primos.count(2))
