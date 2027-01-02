"""---
titulo: Ventana que se desliza: las inversiones
problema: https://cses.fi/problemset/task/3223
original: Sliding Window Inversions
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  v: lista  # 1d list
  puesto: mapa  # fija map mapa
  t: fenwick  # 1d cuenta list lowbit1
entrada: |
  6 4
  5 2 8 3 9 1
salida: |
  3 1 4
---"""
# Un Fenwick dice cuántos hay en la ventana menores o iguales que x. Al entrar uno por la derecha se le
# suman los mayores que él; al salir por la izquierda se le restan los menores.
def pon(i, x):
    while i <= n:
        t[i] += x
        i += i & -i


def hasta(i):
    s = 0
    while i > 0:
        s += t[i]
        i -= i & -i
    return s


n, k = map(int, input().split())
v = list(map(int, input().split()))
puesto = {x: i for i, x in enumerate(sorted(set(v)), 1)}
v = [puesto[x] for x in v]                  # solo importa quién es mayor que quién
t = [0] * (n + 1)
inversiones = 0
for i in range(n):
    inversiones += min(i, k) - hasta(v[i])
    pon(v[i], 1)
    if i >= k:
        pon(v[i - k], -1)
        inversiones -= hasta(v[i - k] - 1)
    if i >= k - 1:
        print(inversiones, end=" ")
print()
