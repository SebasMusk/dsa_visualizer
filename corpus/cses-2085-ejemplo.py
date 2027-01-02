"""---
titulo: El juego de los monstruos, sin ningún orden
problema: https://cses.fi/problemset/task/2085
original: Monster Game II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  s[]: lista  # 1d fija list
  f[]: lista  # 1d fija list
  t: segmentos  # 2d hijos1 intercambia rectas tuple_list
entrada: |
  4 20
  12 3 6 14
  9 4 7 5
salida: |
  116
---"""
# Si el último al que mataste es j, matar a i cuesta dp[j] + f[j] · s[i]: una recta en s[i] por cada j. Se
# quiere la más baja, y como llegan en cualquier orden, se guardan en un árbol de Li Chao: en cada tramo,
# la que gana en el punto medio.
def en(recta, s):
    f, b = recta
    return f * s + b


def pon(r):
    p, izq, der = 1, 0, mayor
    while True:
        medio = (izq + der) // 2
        if en(r, medio) < en(t[p], medio):
            r, t[p] = t[p], r
        if izq == der:
            return
        if en(r, izq) < en(t[p], izq):
            p, der = 2 * p, medio
        elif en(r, der) < en(t[p], der):
            p, izq = 2 * p + 1, medio + 1
        else:
            return


def menor(s):
    p, izq, der = 1, 0, mayor
    mejor = en(t[p], s)
    while izq < der:
        medio = (izq + der) // 2
        if s <= medio:
            p, der = 2 * p, medio
        else:
            p, izq = 2 * p + 1, medio + 1
        mejor = min(mejor, en(t[p], s))
    return mejor


n, x = map(int, input().split())
s = list(map(int, input().split()))
f = list(map(int, input().split()))
mayor = max(s)
t = [(0, 10**18)] * (4 * (mayor + 1))
pon((x, 0))
for i in range(n):
    tiempo = menor(s[i])
    pon((f[i], tiempo))
print(tiempo)
