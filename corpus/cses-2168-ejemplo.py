"""---
titulo: Intervalos dentro de otros
problema: https://cses.fi/problemset/task/2168
original: Nested Ranges Check
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 2d crece ordena tuple_list
  contiene: lista  # 1d list
  dentro: lista  # 1d list
entrada: |
  5
  1 6
  2 4
  4 8
  3 6
  7 9
salida: |
  1 0 0 0 0
  0 1 0 1 0
---"""
# Ordenados por dónde empiezan (y si empatan, primero el largo), los que pueden contener a uno van antes:
# basta con mirar lo más lejos que ha llegado alguno. Para saber quién contiene a alguien, lo mismo desde
# el final.
n = int(input())
v = []
for i in range(n):
    l, r = map(int, input().split())
    v.append((l, r, i))
v.sort(key=lambda t: (t[0], -t[1]))
contiene = [0] * n
dentro = [0] * n
lejos, cerca = 0, 10**10
for l, r, i in v:
    if r <= lejos:
        dentro[i] = 1
    lejos = max(lejos, r)
for l, r, i in reversed(v):
    if r >= cerca:
        contiene[i] = 1
    cerca = min(cerca, r)
print(*contiene)
print(*dentro)
