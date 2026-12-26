"""---
titulo: Escuelas cerca de las casas: divide y vencerás
problema: https://cses.fi/problemset/task/2087
original: Houses and Schools
tema: dp
nivel: 3
autor: ejemplo
vistas:
  ninos: lista  # 1d crece list
  camino: lista  # 1d crece list
  mejor: lista  # 1d list no_enteros
  antes: lista  # 1d fija list
entrada: |
  6 2
  2 7 1 4 6 4
salida: |
  11
---"""
# mejor[i]: lo mínimo que andan los niños de las casas 1..i si la última escuela está en i. Se añade una
# escuela cada vez. La penúltima escuela nunca va hacia atrás al crecer i: se resuelve la i del medio y
# cada mitad busca solo en su parte.
def entre(p, i):                            # lo que andan los de en medio, cada uno a la más cercana de las dos
    m = (p + i) // 2
    a_p = camino[m] - camino[p] - p * (ninos[m] - ninos[p])
    a_i = i * (ninos[i] - ninos[m]) - (camino[i] - camino[m])
    return a_p + a_i


def resuelve(l, r, desde, hasta):
    if l > r:
        return
    i = (l + r) // 2
    mejor[i], elegida = INF, desde
    for p in range(desde, min(i - 1, hasta) + 1):
        c = antes[p] + entre(p, i)
        if c < mejor[i]:
            mejor[i] = c
            elegida = p
    resuelve(l, i - 1, desde, elegida)
    resuelve(i + 1, r, elegida, hasta)


INF = 10**18
n, k = map(int, input().split())
ninos, camino = [0], [0]
for i, c in enumerate(map(int, input().split()), 1):
    ninos.append(ninos[-1] + c)
    camino.append(camino[-1] + c * i)
mejor = [i * ninos[i] - camino[i] for i in range(n + 1)]       # con una sola escuela
for e in range(2, k + 1):
    antes = mejor[:]
    resuelve(e, n, e - 1, n - 1)
total = INF
for i in range(k, n + 1):
    total = min(total, mejor[i] + camino[n] - camino[i] - i * (ninos[n] - ninos[i]))
print(total)
