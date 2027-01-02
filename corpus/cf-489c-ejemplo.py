"""---
titulo: El menor y el mayor número con esas cifras
problema: https://codeforces.com/problemset/problem/489/C
original: Given Length and Sum of Digits...
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  cifras: lista  # 1d crece list
  menor: lista  # 1d cuenta list
  mayor: lista  # 1d fija list
entrada: |
  4 21
salida: |
  1299 9930
---"""
# El mayor: en cada cifra, todo lo que se pueda, de izquierda a derecha.
# El menor es lo mismo leído del revés, pero no puede empezar por 0: se aparta un 1 para la primera cifra.
def reparte(m, s):
    cifras = []
    for _ in range(m):
        c = min(9, s)
        cifras.append(c)
        s -= c
    return cifras


m, s = map(int, input().split())
if m == 1 and s == 0:
    print(0, 0)
elif s == 0 or s > 9 * m:
    print(-1, -1)
else:
    menor = reparte(m, s - 1)[::-1]
    menor[0] += 1
    mayor = reparte(m, s)
    print("".join(map(str, menor)), "".join(map(str, mayor)))
