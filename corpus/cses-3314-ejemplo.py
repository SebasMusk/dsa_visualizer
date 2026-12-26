"""---
titulo: Bajar de montaña en montaña
problema: https://cses.fi/problemset/task/3314
original: Mountain Range
tema: dp
nivel: 3
autor: ejemplo
vistas:
  alto: lista  # 1d fija list
  izq: lista  # 1d list
  der: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  st: segmentos  # 1d hijos1 list
entrada: |
  8
  20 15 17 35 25 40 12 19
salida: |
  5
---"""
# Desde una se llega a todas las que tiene a cada lado hasta la primera igual o más alta. De más baja a
# más alta, cada una mira la mejor ruta que hay en su tramo: para eso, un árbol de segmentos con el
# máximo.
n = int(input())
alto = list(map(int, input().split()))
izq, der = [0] * n, [n - 1] * n             # hasta dónde se ve por cada lado
pila = []
for i in range(n):
    while pila and alto[pila[-1]] < alto[i]:
        pila.pop()
    if pila:
        izq[i] = pila[-1] + 1
    pila.append(i)
pila = []
for i in range(n - 1, -1, -1):
    while pila and alto[pila[-1]] < alto[i]:
        pila.pop()
    if pila:
        der[i] = pila[-1] - 1
    pila.append(i)

st = [0] * (2 * n)
for i in sorted(range(n), key=lambda i: alto[i]):
    mejor = 0
    l, r = izq[i] + n, der[i] + n + 1
    while l < r:
        if l % 2 == 1:
            mejor = max(mejor, st[l])
            l += 1
        if r % 2 == 1:
            r -= 1
            mejor = max(mejor, st[r])
        l //= 2
        r //= 2
    p = i + n
    st[p] = mejor + 1
    p //= 2
    while p >= 1:
        st[p] = max(st[2 * p], st[2 * p + 1])
        p //= 2
print(max(st))
