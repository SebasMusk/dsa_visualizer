"""---
titulo: Reconstruir un árbol desde dos recorridos
problema: https://cses.fi/problemset/task/1702
original: Tree Traversals
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  pre: lista  # 1d fija list
  ino: lista  # 1d fija list
  sitio: mapa  # fija map mapa
entrada: |
  6
  4 2 1 3 6 5
  1 2 3 4 5 6
salida: |
  1 3 2 5 6 4
---"""
# El primero del preorden es la raíz. En el inorden, lo de su izquierda es un hijo y lo de su derecha, el
# otro.
import sys

sys.setrecursionlimit(300000)


class Nodo:
    def __init__(self, valor):
        self.valor = valor
        self.izq = None
        self.der = None


def monta(l, r):                            # el árbol de ino[l:r]
    global sig
    if l == r:
        return None
    raiz = Nodo(pre[sig])
    sig += 1
    m = sitio[raiz.valor]
    raiz.izq = monta(l, m)
    raiz.der = monta(m + 1, r)
    return raiz


def postorden(u):
    if u is None:
        return
    postorden(u.izq)
    postorden(u.der)
    print(u.valor, end=" ")


n = int(input())
pre = list(map(int, input().split()))
ino = list(map(int, input().split()))
sitio = {x: i for i, x in enumerate(ino)}   # dónde está cada uno en el inorden
sig = 0                                     # por dónde va el preorden
postorden(monta(0, n))
print()
