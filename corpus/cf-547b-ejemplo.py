"""---
titulo: El mejor mínimo para cada tamaño de grupo
problema: https://codeforces.com/problemset/problem/547/B
original: Mike and Feet
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  izq: lista  # 1d list
  der: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  mejor: lista  # 1d list seguidos
entrada: |
  7
  2 5 4 6 3 7 1
salida: |
  7 4 4 3 3 2 1
---"""
# Cada uno es el más bajo en un tramo que llega hasta el primer menor de cada lado: los dos salen con una
# pila. Si su tramo mide t, su altura sirve para los grupos de t, y también para los más pequeños.
n = int(input())
a = list(map(int, input().split()))
izq, der = [-1] * n, [n] * n
pila = []
for i in range(n):
    while pila and a[pila[-1]] >= a[i]:
        der[pila.pop()] = i
    if pila:
        izq[i] = pila[-1]
    pila.append(i)
mejor = [0] * (n + 2)
for i in range(n):
    t = der[i] - izq[i] - 1
    mejor[t] = max(mejor[t], a[i])
for t in range(n - 1, 0, -1):
    mejor[t] = max(mejor[t], mejor[t + 1])
print(*mejor[1:n + 1])
