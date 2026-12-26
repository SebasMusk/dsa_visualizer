"""---
titulo: La racha más larga, cambiando bits
problema: https://cses.fi/problemset/task/1188
original: Bit Inversions
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  cortes: lista  # 1d crece list mengua seguidos
  cuantas: mapa  # map mapa
  largos: monticulo  # 1d heapq list
entrada: |
  00110100
  4
  4 5 1 7
salida: |
  2 2 2 3
---"""
# Se guardan los cortes, que son los sitios donde el bit cambia, y lo que mide cada racha. Al cambiar un bit, los dos cortes que tiene a los lados aparecen o desaparecen. En el
# montículo, una racha que ya no está se tira cuando llega arriba.
from bisect import bisect_left
from heapq import heappush, heappop


def pon(largo):
    cuantas[largo] = cuantas.get(largo, 0) + 1
    heappush(largos, -largo)


def alterna(p):                             # quita el corte de p o, si no lo hay, lo pone
    if p == 0 or p == n:
        return
    i = bisect_left(cortes, p)
    if cortes[i] == p:
        ant, sig = cortes[i - 1], cortes[i + 1]
        cortes.pop(i)
        cuantas[p - ant] -= 1
        cuantas[sig - p] -= 1
        pon(sig - ant)
    else:
        ant, sig = cortes[i - 1], cortes[i]
        cortes.insert(i, p)
        cuantas[sig - ant] -= 1
        pon(p - ant)
        pon(sig - p)


s = input()
m = int(input())
n = len(s)
cortes = [0, n]
largos, cuantas = [], {}
pon(n)
for i in range(1, n):
    if s[i] != s[i - 1]:
        alterna(i)
for x in map(int, input().split()):
    alterna(x - 1)
    alterna(x)
    while cuantas[-largos[0]] == 0:
        heappop(largos)
    print(-largos[0], end=" ")
print()
