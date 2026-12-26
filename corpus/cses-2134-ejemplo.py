"""---
titulo: El máximo de un camino: descomposición en caminos pesados
problema: https://cses.fi/problemset/task/2134
original: Path Queries II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  valor: lista  # 1d fija list
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: lista  # 1d list
  hondo: lista  # 1d list
  tam: lista  # 1d cuenta list
  cabeza: lista  # 1d list
  pos: lista  # 1d list
  t: segmentos  # 1d hijos1 list
entrada: |
  7 3
  2 4 1 3 3 6 5
  1 2
  1 3
  2 4
  2 5
  3 6
  6 7
  2 5 3
  1 2 1
  2 4 5
salida: |
  4 3
---"""
# Cada nodo sigue por su hijo más grande: así, de cualquier nodo a la raíz se cambia de cadena pocas
# veces. Cada cadena ocupa un tramo seguido de un árbol de segmentos.
import sys

sys.setrecursionlimit(300000)


def mide(u, p):
    padre[u] = p
    hondo[u] = hondo[p] + 1
    tam[u] = 1
    for v in adj[u]:
        if v != p:
            mide(v, u)
            tam[u] += tam[v]


def corta(u, c):                            # c: el primero de su cadena
    global reloj
    cabeza[u] = c
    pos[u] = reloj
    reloj += 1
    pesado = 0
    for v in adj[u]:
        if v != padre[u] and (pesado == 0 or tam[v] > tam[pesado]):
            pesado = v
    if pesado == 0:
        return
    corta(pesado, c)
    for v in adj[u]:
        if v != padre[u] and v != pesado:
            corta(v, v)


def pon(i, x):
    i += n
    t[i] = x
    while i > 1:
        i //= 2
        t[i] = max(t[2 * i], t[2 * i + 1])


def maximo(l, r):                           # de l a r, los dos incluidos
    m = 0
    l += n
    r += n + 1
    while l < r:
        if l % 2 == 1:
            m = max(m, t[l])
            l += 1
        if r % 2 == 1:
            r -= 1
            m = max(m, t[r])
        l //= 2
        r //= 2
    return m


n, q = map(int, input().split())
valor = [0] + list(map(int, input().split()))
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
padre, hondo, tam = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
cabeza, pos = [0] * (n + 1), [0] * (n + 1)
t = [0] * (2 * n)
reloj = 0
mide(1, 0)
corta(1, 1)
for u in range(1, n + 1):
    pon(pos[u], valor[u])
for _ in range(q):
    tipo, a, b = map(int, input().split())
    if tipo == 1:
        pon(pos[a], b)
        continue
    m = 0
    while cabeza[a] != cabeza[b]:           # sube el que tiene la cabeza más honda
        if hondo[cabeza[a]] < hondo[cabeza[b]]:
            a, b = b, a
        m = max(m, maximo(pos[cabeza[a]], pos[a]))
        a = padre[cabeza[a]]
    if pos[a] > pos[b]:
        a, b = b, a
    print(max(m, maximo(pos[a], pos[b])), end=" ")
print()
