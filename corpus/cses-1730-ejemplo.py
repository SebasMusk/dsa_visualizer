"""---
titulo: El juego del Nim
problema: https://cses.fi/problemset/task/1730
original: Nim Game I
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  monton: lista  # 1d list
entrada: |
  2
  3
  5 7 5
  2
  4 4
salida: |
  first
  second
---"""
# Pierde quien se encuentra XOR 0: desde ahí, cualquier jugada lo estropea, y desde otro siempre hay una
# que lo deja a 0.
for _ in range(int(input())):
    n = int(input())
    monton = list(map(int, input().split()))
    x = 0
    for m in monton:
        x ^= m
    print("first" if x != 0 else "second")
