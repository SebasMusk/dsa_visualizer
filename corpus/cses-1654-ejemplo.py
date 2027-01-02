"""---
titulo: Sumas sobre subconjuntos (SOS)
problema: https://cses.fi/problemset/task/1654
original: SOS Bit Problem
tema: bits
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  dentro: lista  # 1d cuenta list
  contiene: lista  # 1d cuenta list
entrada: |
  5
  3 7 2 9 2
salida: |
  3 2 5
  4 1 5
  2 4 4
  1 1 3
  2 4 4
---"""
# dentro[m]: cuántos números son un subconjunto de los bits de m. Se suma bit a bit, como en un cubo de n
# dimensiones.
n = int(input())
a = list(map(int, input().split()))
B = max(a).bit_length()                     # cuántos bits hacen falta
dentro, contiene = [0] * (1 << B), [0] * (1 << B)
for x in a:
    dentro[x] += 1
    contiene[x] += 1
for b in range(B):
    for m in range(1 << B):
        if m >> b & 1:
            dentro[m] += dentro[m ^ 1 << b]
        else:
            contiene[m] += contiene[m | 1 << b]
todos = (1 << B) - 1
for x in a:                                 # los que caben en x, los que contienen a x, los que comparten algún bit
    print(dentro[x], contiene[x], n - dentro[todos ^ x])
