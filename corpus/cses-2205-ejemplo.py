"""---
titulo: Código Gray
problema: https://cses.fi/problemset/task/2205
original: Gray Code
tema: bits
nivel: 1
autor: ejemplo
vistas:
entrada: |
  3
salida: |
  000
  001
  011
  010
  110
  111
  101
  100
---"""
# i ^ (i >> 1): al pasar de i a i + 1 solo cambia un bit.
n = int(input())
for i in range(1 << n):
    g = i ^ (i >> 1)
    print(format(g, f"0{n}b"))
