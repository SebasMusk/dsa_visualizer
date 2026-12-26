"""---
titulo: Quién gana con estos movimientos
problema: https://cses.fi/problemset/task/1729
original: Stick Game
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  quita: lista  # 1d fija list
  gana: lista  # 1d list no_enteros
entrada: |
  10 3
  1 3 4
salida: |
  WLWWWWLWLW
---"""
# gana[i]: con i palos, ¿gana el que mueve? Sí, si alguna jugada deja al otro en una posición perdedora.
n, k = map(int, input().split())
quita = list(map(int, input().split()))
gana = [False] * (n + 1)
for i in range(1, n + 1):
    for p in quita:
        if p <= i and not gana[i - p]:
            gana[i] = True
print("".join("W" if gana[i] else "L" for i in range(1, n + 1)))
