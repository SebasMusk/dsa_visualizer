"""---
titulo: Vacaciones sin repetir plan
problema: https://codeforces.com/problemset/problem/698/A
original: Vacations
tema: dp
nivel: 2
autor: ejemplo
vistas:
  d: rejilla  # 2d dos_indices list
entrada: |
  6
  1 3 2 2 0 3
salida: |
  2
---"""
# d[i][q]: los menos descansos en los i primeros días si el último se hace q: 0, nada; 1, un concurso; 2,
# el gimnasio. Lo que se hace un día no se puede hacer al siguiente.
INF = 10**9
n = int(input())
d = [[INF] * 3 for _ in range(n + 1)]
d[0][0] = 0
for i, hay in enumerate(map(int, input().split()), 1):       # hay: 1, concurso; 2, gimnasio; 3, los dos
    d[i][0] = min(d[i - 1]) + 1
    if hay & 1:
        d[i][1] = min(d[i - 1][0], d[i - 1][2])
    if hay & 2:
        d[i][2] = min(d[i - 1][0], d[i - 1][1])
print(min(d[n]))
