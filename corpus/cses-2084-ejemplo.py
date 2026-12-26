"""---
titulo: El juego de los monstruos: truco de la envolvente
problema: https://cses.fi/problemset/task/2084
original: Monster Game I
tema: dp
nivel: 3
autor: ejemplo
vistas:
  s: lista  # 1d fija list
  f: lista  # 1d fija list
  rectas: rectas  # 2d crece deque mengua parejas rectas
entrada: |
  5 100
  20 30 40 50 90
  90 60 20 20 10
salida: |
  5800
---"""
# dp[i] = mínimo de dp[j] + f[j]·s[i]: cada j es una recta y se pregunta por la más baja en x = s[i]. Las
# pendientes bajan y las x suben: basta una cola con las rectas que alguna vez son la más baja.
from collections import deque


def en(recta, x):
    m, b = recta
    return m * x + b


def sobra(a, b, c):                         # b nunca gana: a y c se cortan por debajo de ella
    return (c[1] - a[1]) * (a[0] - b[0]) <= (b[1] - a[1]) * (a[0] - c[0])


n, f0 = map(int, input().split())
s = list(map(int, input().split()))
f = list(map(int, input().split()))
rectas = deque([(f0, 0)])                   # (pendiente, término independiente)
for i in range(n):
    while len(rectas) > 1 and en(rectas[1], s[i]) <= en(rectas[0], s[i]):
        rectas.popleft()
    dp = en(rectas[0], s[i])
    nueva = (f[i], dp)
    while len(rectas) > 1 and sobra(rectas[-2], rectas[-1], nueva):
        rectas.pop()
    rectas.append(nueva)
print(dp)
