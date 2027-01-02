"""---
titulo: El trozo que más suma, con largo entre a y b
problema: https://cses.fi/problemset/task/1644
original: Maximum Subarray Sum II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  pre: lista  # 1d crece list
  ventana: cola  # 1d crece deque mengua
entrada: |
  8 2 4
  -1 3 -2 5 3 -5 2 2
salida: |
  9
---"""
# La suma de un trozo es una resta de prefijos. Para cada final hace falta el prefijo menor de entre los que dejan un largo permitido: esa ventana se mueve con el final. En la
# cola solo se quedan los que aún pueden ser el menor: al llegar uno, los mayores de antes ya no sirven.
from collections import deque

n, a, b = map(int, input().split())
pre = [0]
for x in map(int, input().split()):
    pre.append(pre[-1] + x)
ventana = deque()                           # posiciones, con sus prefijos de menor a mayor
mejor = -10**18
for i in range(a, n + 1):
    while ventana and pre[ventana[-1]] >= pre[i - a]:
        ventana.pop()
    ventana.append(i - a)
    if ventana[0] < i - b:
        ventana.popleft()
    mejor = max(mejor, pre[i] - pre[ventana[0]])
print(mejor)
