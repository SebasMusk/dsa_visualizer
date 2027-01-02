"""---
titulo: Preorden, inorden y postorden
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  pre: lista  # 1d crece list
  ino: lista  # 1d crece list
  post: lista  # 1d crece list
entrada: |
  4 2 6 1 3 5
salida: |
  preorden:  4 2 1 3 6 5
  inorden:   1 2 3 4 5 6
  postorden: 1 3 2 5 6 4
---"""
# Los tres recorridos se diferencian solo en cuándo se apunta el nodo: antes, entre sus hijos o después.
class Nodo:
    def __init__(self, valor):
        self.valor = valor
        self.izq = None
        self.der = None

def mete(raiz, x):                      # un árbol de búsqueda, para tener algo que recorrer
    if raiz is None:
        return Nodo(x)
    if x < raiz.valor:
        raiz.izq = mete(raiz.izq, x)
    else:
        raiz.der = mete(raiz.der, x)
    return raiz

def recorre(nodo):
    if nodo is None:
        return
    pre.append(nodo.valor)
    recorre(nodo.izq)
    ino.append(nodo.valor)
    recorre(nodo.der)
    post.append(nodo.valor)

raiz = None
for x in map(int, input().split()):
    raiz = mete(raiz, x)
pre, ino, post = [], [], []
recorre(raiz)
print("preorden: ", *pre)
print("inorden:  ", *ino)
print("postorden:", *post)
