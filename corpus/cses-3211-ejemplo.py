"""---
titulo: Cuántos xor distintos se pueden sacar
problema: https://cses.fi/problemset/task/3211
original: Number of Subset Xors
tema: bits
nivel: 2
autor: ejemplo
vistas:
  base: lista  # 1d crece list ordena
entrada: |
  4
  6 3 5 8
salida: |
  8
---"""
# Se guarda una base: números que no se consiguen unos con otros, cada uno con un bit más alto distinto. Un número nuevo se reduce con ellos; si queda
# algo, entra. Con r en la base salen 2^r valores.
n = int(input())
base = []                       # de mayor a menor
for x in map(int, input().split()):
    for b in base:
        x = min(x, x ^ b)       # le quita el bit alto de b, si lo tiene
    if x:
        base.append(x)
        base.sort(reverse=True)
print(2 ** len(base))
