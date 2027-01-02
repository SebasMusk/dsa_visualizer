"""---
titulo: Tríos que van de mayor a menor
problema: https://codeforces.com/problemset/problem/61/E
original: Enemy is weak
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  puesto: mapa  # fija map mapa
  bit: fenwick  # 1d cuenta list lowbit1
entrada: |
  6
  9 4 7 2 5 1
salida: |
  10
---"""
# Se cuenta por el de en medio: los mayores que tiene delante por los menores que tiene detrás. Con un
# Fenwick en el que se van apuntando los que ya han pasado salen los dos.
def suma(i):
    while i <= n:
        bit[i] += 1
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += bit[i]
        i -= i & -i
    return s


n = int(input())
a = list(map(int, input().split()))
puesto = {x: k for k, x in enumerate(sorted(a), 1)}        # del 1 al n
bit = [0] * (n + 1)
trios = 0
for i in range(n):
    k = puesto[a[i]]
    menores = hasta(k)                      # de los que ya han pasado
    mayores = i - menores
    trios += mayores * (k - 1 - menores)
    suma(k)
print(trios)
