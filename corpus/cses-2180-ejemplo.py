"""---
titulo: Una moneda en cada casilla
problema: https://cses.fi/problemset/task/2180
original: Coin Arrangement
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  arriba: lista  # 1d fija list
  abajo: lista  # 1d fija list
entrada: |
  5
  0 3 0 1 0
  2 0 1 1 2
salida: |
  4
---"""
# De izquierda a derecha, lo que sobra o falta en cada fila se pasa a la columna siguiente. Pero si en una fila sobra y en la otra falta, sale más barato pasarlo de fila.
n = int(input())
arriba = list(map(int, input().split()))
abajo = list(map(int, input().split()))
pasos = x = y = 0                               # x, y: lo que sobra arriba y abajo
for i in range(n):
    x += arriba[i] - 1
    y += abajo[i] - 1
    if x * y < 0:
        k = min(abs(x), abs(y))
        pasos += k
        if x > 0:
            x, y = x - k, y + k
        else:
            x, y = x + k, y - k
    pasos += abs(x) + abs(y)
print(pasos)
