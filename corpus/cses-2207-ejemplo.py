"""---
titulo: El juego de Grundy: partir montones
problema: https://cses.fi/problemset/task/2207
original: Grundy's Game
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  montones: lista  # 1d fija list
  grundy: lista  # 1d cuenta list
  salen: lista  # 1d crece set
entrada: |
  3
  6
  7
  8
salida: |
  first
  second
  first
---"""
# Partir un montón en dos distintos es jugar a dos juegos a la vez: su valor es el XOR. El de n es el
# menor número que no sale en ninguna jugada (mex). De 1222 en adelante no se ha encontrado ningún montón
# que valga 0: siempre gana quien empieza.
montones = [int(input()) for _ in range(int(input()))]
N = min(1222, max(montones))
grundy = [0] * (N + 1)
for n in range(1, N + 1):
    salen = set()
    a = 1
    while 2 * a < n:
        salen.add(grundy[a] ^ grundy[n - a])
        a += 1
    while grundy[n] in salen:
        grundy[n] += 1
for n in montones:
    print("first" if n > N or grundy[n] != 0 else "second")
