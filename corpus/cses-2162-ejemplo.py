"""---
titulo: Josefo: uno sí y otro no
problema: https://cses.fi/problemset/task/2162
original: Josephus Problem I
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  circulo: cola  # 1d crece deque mengua
entrada: |
  7
salida: |
  2 4 6 1 5 3 7
---"""
# Una cola hace de círculo: el que se salva vuelve al final, y el siguiente se va.
from collections import deque

n = int(input())
circulo = deque(range(1, n + 1))
while circulo:
    circulo.append(circulo.popleft())
    print(circulo.popleft(), end=" ")
print()
