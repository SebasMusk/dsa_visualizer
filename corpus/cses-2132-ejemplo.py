"""---
titulo: Que no baje nunca, subiendo o bajando lo justo
problema: https://cses.fi/problemset/task/2132
original: Increasing Array II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  pq: monticulo  # 1d heapq list
entrada: |
  6
  4 7 3 6 2 8
salida: |
  8
---"""
# Si el que llega es menor que el máximo de los de antes, hay que juntarlos, y cuesta lo que se llevan, se
# encuentren donde se encuentren. A partir de ahí cuenta como si los dos valieran lo que el pequeño: se
# saca el máximo y se mete otra vez el nuevo.
from heapq import heappush, heappop

n = int(input())
pq = []                                     # con el signo cambiado, para que arriba esté el máximo
total = 0
for x in map(int, input().split()):
    heappush(pq, -x)
    if -pq[0] > x:
        total += -pq[0] - x
        heappop(pq)
        heappush(pq, -x)
print(total)
