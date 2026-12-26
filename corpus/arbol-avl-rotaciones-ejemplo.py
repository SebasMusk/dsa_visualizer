"""---
titulo: Árbol AVL: rotaciones
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  7
  10 20 30 25 28 5 4
salida: |
  4 5 10 20 25 28 30
  3
---"""
# Un árbol de búsqueda en el que un lado nunca es más de un piso más alto que el otro: en cuanto pasa, se
# rota.
class Nodo:
    def __init__(self, valor):
        self.valor = valor
        self.alto = 1
        self.izq = None
        self.der = None


def alto(t):
    return t.alto if t else 0


def mide(t):
    t.alto = 1 + max(alto(t.izq), alto(t.der))


def a_la_derecha(t):                        # sube el hijo izquierdo
    sube = t.izq
    t.izq = sube.der
    sube.der = t
    mide(t)
    mide(sube)
    return sube


def a_la_izquierda(t):                      # sube el hijo derecho
    sube = t.der
    t.der = sube.izq
    sube.izq = t
    mide(t)
    mide(sube)
    return sube


def mete(t, v):
    if t is None:
        return Nodo(v)
    if v == t.valor:
        return t
    if v < t.valor:
        t.izq = mete(t.izq, v)
    else:
        t.der = mete(t.der, v)
    mide(t)
    pesa = alto(t.izq) - alto(t.der)
    if pesa > 1:
        if v > t.izq.valor:
            t.izq = a_la_izquierda(t.izq)
        return a_la_derecha(t)
    if pesa < -1:
        if v < t.der.valor:
            t.der = a_la_derecha(t.der)
        return a_la_izquierda(t)
    return t


def escribe(t):
    if t is None:
        return
    escribe(t.izq)
    print(t.valor, end=" ")
    escribe(t.der)


n = int(input())
raiz = None
for v in map(int, input().split()):
    raiz = mete(raiz, v)
escribe(raiz)
print()
print(alto(raiz))
