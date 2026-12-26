"""---
titulo: Josefo con un set que sabe contar
problema: https://cses.fi/problemset/task/2163
original: Josephus Problem II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  bit: fenwick  # 1d list lowbit1
entrada: |
  7 2
salida: |
  3 6 2 7 5 1 4
---"""
# Un Fenwick con un 1 por cada niño que sigue en el corro. Para saber quién está en la posición pos se baja por él, de la potencia de dos más grande a la más pequeña: así no hay que
# ir pasando de uno en uno.
n, k = map(int, input().split())
bit = [i & -i for i in range(n + 1)]        # con todos a 1, cada casilla suma lo que mide su tramo
pos = 0
for quedan in range(n, 0, -1):
    pos = (pos + k) % quedan
    i, falta, salto = 0, pos + 1, 1 << 18
    while salto:
        if i + salto <= n and bit[i + salto] < falta:
            i += salto
            falta -= bit[i]
        salto //= 2
    i += 1
    print(i, end=" ")
    while i <= n:                           # y se va
        bit[i] -= 1
        i += i & -i
print()
