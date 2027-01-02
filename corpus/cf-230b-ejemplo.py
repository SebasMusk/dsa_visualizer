"""---
titulo: Números con justo tres divisores
problema: https://codeforces.com/problemset/problem/230/B
original: T-primes
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  primo: lista  # 1d list no_enteros
entrada: |
  6
  4 5 81 1 121 25
salida: |
  YES
  NO
  NO
  NO
  YES
  YES
---"""
# Solo los tienen los cuadrados de los primos: 1, p y p². Con una criba hasta la raíz del mayor basta para todos.
from math import isqrt

n = int(input())
a = list(map(int, input().split()))
tope = isqrt(max(a))
primo = [True] * (tope + 1)
for p in range(2, isqrt(tope) + 1):
    if primo[p]:
        for m in range(p * p, tope + 1, p):
            primo[m] = False
for x in a:
    raiz = isqrt(x)
    print("YES" if x > 1 and raiz * raiz == x and primo[raiz] else "NO")
