"""---
titulo: Un círculo partido en tramos que no pasen de k
problema: https://cses.fi/problemset/task/1191
original: Cyclic Array
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  sig: funcional  # 1d list salta todos_saltan
entrada: |
  8 7
  3 2 4 1 5 2 3 3
salida: |
  4
---"""
# Desde cada sitio, el tramo llega lo más lejos que puede, y ahí empieza el siguiente: es un grafo con una
# flecha por nodo. Siguiéndolas se acaba en un ciclo, y empezando por un sitio del ciclo salen los menos
# tramos.
n, k = map(int, input().split())
x = list(map(int, input().split()))
sig = [0] * n                               # dónde empieza el tramo siguiente al que empieza en i
suma = j = 0
for i in range(n):
    while j < i + n and suma + x[j % n] <= k:
        suma += x[j % n]
        j += 1
    sig[i] = j % n
    suma -= x[i]
p = 0
for _ in range(n):                          # después de n pasos ya está en el ciclo
    p = sig[p]
tramos = van = 0
while van < n:
    van += (sig[p] - p - 1) % n + 1         # si vuelve al mismo sitio, los n
    p = sig[p]
    tramos += 1
print(tramos)
