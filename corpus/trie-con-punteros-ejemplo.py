"""---
titulo: Trie con punteros
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  q: texto  # fija str texto
entrada: |
  5
  casa
  caso
  cal
  sol
  sala
  caso
salida: |
  SI
---"""
# Un árbol con una letra en cada rama: las palabras que empiezan igual comparten el camino. Para buscar
# una se baja letra a letra; si falta una rama, no está, y si se llega al final, falta ver si ahí acababa
# alguna.
class Trie:
    def __init__(self):
        self.hijos = {}
        self.fin = False


def esta(q):
    t = raiz
    for c in q:
        if c not in t.hijos:
            return False
        t = t.hijos[c]
    return t.fin


raiz = Trie()
for _ in range(int(input())):
    t = raiz
    for c in input():
        if c not in t.hijos:
            t.hijos[c] = Trie()
        t = t.hijos[c]
    t.fin = True
print("SI" if esta(input()) else "NO")
