"""---
titulo: Cortar y pegar trozos de un texto: treap en arrays
problema: https://cses.fi/problemset/task/2072
original: Cut and Paste
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  7 2
  CABALLO
  3 5
  2 4
salida: |
  CBALALO
---"""
# Un treap en el que la posición de cada letra no se guarda: es cuántas quedan a su izquierda. Partir el
# árbol por una posición y volver a juntar dos trozos cuesta lo que mide de alto, así que se puede cortar
# y pegar sin mover las letras.
from random import random


def cuenta(t):
    tam[t] = tam[izq[t]] + 1 + tam[der[t]]


def parte(t, k):                            # en uno, los k primeros; en el otro, los demás
    if t == 0:
        return 0, 0
    if tam[izq[t]] < k:
        der[t], b = parte(der[t], k - tam[izq[t]] - 1)
        cuenta(t)
        return t, b
    a, izq[t] = parte(izq[t], k)
    cuenta(t)
    return a, t


def junta(a, b):                            # todo lo de a va antes que lo de b
    if a == 0 or b == 0:
        return a + b
    if suerte[a] > suerte[b]:
        der[a] = junta(der[a], b)
        cuenta(a)
        return a
    izq[b] = junta(a, izq[b])
    cuenta(b)
    return b


def escribe(t):
    if t == 0:
        return
    escribe(izq[t])
    print(letra[t], end="")
    escribe(der[t])


n, m = map(int, input().split())
letra = " " + input()
izq, der = [0] * (n + 1), [0] * (n + 1)
tam = [0] + [1] * n
suerte = [random() for _ in range(n + 1)]
raiz = 0
for i in range(1, n + 1):
    raiz = junta(raiz, i)
for _ in range(m):
    l, r = map(int, input().split())
    a, c = parte(raiz, r)
    a, b = parte(a, l - 1)
    raiz = junta(junta(a, c), b)            # el trozo [l, r], al final
escribe(raiz)
print()
