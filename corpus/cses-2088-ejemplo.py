"""---
titulo: Partir una lista pagando lo que suma: Knuth
problema: https://cses.fi/problemset/task/2088
original: Knuth Division
tema: dp
nivel: 3
autor: ejemplo
vistas:
  suma: lista  # 1d crece list
  coste: rejilla  # 2d dos_indices list
  corte: rejilla  # 2d dos_indices list seguidos
entrada: |
  5
  2 7 3 2 5
salida: |
  43
---"""
# coste[l][r]: lo mínimo para partir a[l..r) en piezas de uno. Partirlo cuesta lo que suma, se corte por
# donde se corte. El mejor corte de un tramo está entre los de sus dos tramos con uno menos: con eso casi
# no hay que buscar.
n = int(input())
suma = [0]
for x in map(int, input().split()):
    suma.append(suma[-1] + x)
coste = [[0] * (n + 1) for _ in range(n + 1)]
corte = [[0] * (n + 1) for _ in range(n + 1)]
for i in range(n):
    corte[i][i + 1] = i
for largo in range(2, n + 1):
    for l in range(n - largo + 1):
        r = l + largo
        coste[l][r] = 10**18
        for k in range(max(l + 1, corte[l][r - 1]), min(r - 1, corte[l + 1][r]) + 1):
            c = coste[l][k] + coste[k][r] + suma[r] - suma[l]
            if c < coste[l][r]:
                coste[l][r] = c
                corte[l][r] = k
print(coste[0][n])
