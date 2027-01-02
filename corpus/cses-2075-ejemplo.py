"""---
titulo: Ordenar dando la vuelta a tramos: un treap
problema: https://cses.fi/problemset/task/2075
original: Reversal Sorting
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
entrada: |
  5
  3 5 1 4 2
salida: |
  5
  1 3
  2 5
  3 4
  4 4
  5 5
---"""
# Se pone el 1 en su sitio dando la vuelta al tramo que va hasta él, luego el 2… Son n vueltas como mucho,
# pero de tramos largos: un treap las hace cortando y pegando, y apunta la vuelta para darla cuando haga
# falta. Cada nodo sabe cuál es el menor de los suyos, y así se encuentra el siguiente.
import sys
from random import random

sys.setrecursionlimit(10000)


class Nodo:
    def __init__(self, valor):
        self.valor = self.menor = valor
        self.tam = 1
        self.prioridad = random()
        self.girado = False
        self.izq = self.der = None


def tam(t):
    return t.tam if t else 0


def menor(t):
    return t.menor if t else 10**9


def baja(t):
    if t.girado:
        t.izq, t.der = t.der, t.izq
        if t.izq:
            t.izq.girado = not t.izq.girado
        if t.der:
            t.der.girado = not t.der.girado
        t.girado = False


def sube(t):
    t.tam = tam(t.izq) + 1 + tam(t.der)
    t.menor = min(t.valor, menor(t.izq), menor(t.der))
    return t


def corta(t, k):                            # los k primeros, y los demás
    if t is None:
        return None, None
    baja(t)
    if tam(t.izq) >= k:
        a, t.izq = corta(t.izq, k)
        return a, sube(t)
    t.der, b = corta(t.der, k - tam(t.izq) - 1)
    return sube(t), b


def pega(a, b):
    if a is None or b is None:
        return a or b
    baja(a)
    baja(b)
    if a.prioridad > b.prioridad:
        a.der = pega(a.der, b)
        return sube(a)
    b.izq = pega(a, b.izq)
    return sube(b)


def donde_menor(t):                         # en qué puesto está el menor, contando desde 1
    baja(t)
    if t.valor == t.menor:
        return tam(t.izq) + 1
    if menor(t.izq) == t.menor:
        return donde_menor(t.izq)
    return tam(t.izq) + 1 + donde_menor(t.der)


n = int(input())
t = None
for x in map(int, input().split()):
    t = pega(t, Nodo(x))
print(n)
for i in range(1, n + 1):                   # t: los que faltan por colocar
    k = donde_menor(t)
    print(i, i + k - 1)
    a, resto = corta(t, k)
    a.girado = not a.girado
    hecho, quedan = corta(a, 1)             # el menor, que ha pasado al principio
    t = pega(quedan, resto)
