"""---
titulo: Las dos cadenas de bits más parecidas
problema: https://cses.fi/problemset/task/2136
original: Hamming Distance
tema: bits
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  4 6
  110111
  001000
  100001
  101000
salida: |
  1
---"""
# El XOR de dos números tiene un 1 donde son distintos: basta con contar sus unos.
n, k = map(int, input().split())
a = [int(input(), 2) for _ in range(n)]
menos = k
for i in range(n):
    for j in range(i):
        distintos = a[i] ^ a[j]
        menos = min(menos, bin(distintos).count("1"))
print(menos)
