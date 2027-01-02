"""---
titulo: Dar la vuelta a trozos de un texto: treap con avisos
problema: https://cses.fi/problemset/task/2073
original: Substring Reversals
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  6 2
  MARTES
  2 5
  1 4
salida: |
  RTEMAS
---"""
# Como en cortar y pegar, la posición es cuántos quedan a la izquierda. Para dar la vuelta a un trozo
# basta con apuntarlo en su raíz: cambiar izquierda por derecha en todos sus nodos se va haciendo al bajar
# por ellos.
from random import random


class Nodo:
    def __init__(self, letra):
        self.letra = letra
        self.suerte = random()
        self.tam = 1
        self.girar = False
        self.izq = None
        self.der = None


def tam(t):
    return t.tam if t else 0


def baja(t):
    if not t.girar:
        return
    t.izq, t.der = t.der, t.izq
    for hijo in (t.izq, t.der):
        if hijo:
            hijo.girar = not hijo.girar
    t.girar = False


def cuenta(t):
    t.tam = tam(t.izq) + 1 + tam(t.der)
    return t


def parte(t, k):                            # los k primeros, y los demás
    if t is None:
        return None, None
    baja(t)
    if tam(t.izq) < k:
        t.der, b = parte(t.der, k - tam(t.izq) - 1)
        return cuenta(t), b
    a, t.izq = parte(t.izq, k)
    return a, cuenta(t)


def junta(a, b):
    if a is None or b is None:
        return a or b
    if a.suerte > b.suerte:
        baja(a)
        a.der = junta(a.der, b)
        return cuenta(a)
    baja(b)
    b.izq = junta(a, b.izq)
    return cuenta(b)


def escribe(t):
    if t is None:
        return
    baja(t)
    escribe(t.izq)
    print(t.letra, end="")
    escribe(t.der)


n, m = map(int, input().split())
raiz = None
for c in input():
    raiz = junta(raiz, Nodo(c))
for _ in range(m):
    l, r = map(int, input().split())
    a, c = parte(raiz, r)
    a, b = parte(a, l - 1)
    b.girar = not b.girar
    raiz = junta(junta(a, b), c)
escribe(raiz)
print()
