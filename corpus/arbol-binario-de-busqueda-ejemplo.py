"""---
titulo: Árbol binario de búsqueda
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  orden: lista  # 1d crece list
entrada: |
  8
  50 30 70 20 40 60 80 35
salida: |
  20 30 35 40 50 60 70 80
---"""
# A la izquierda de cada nodo van los menores y a la derecha, los demás. Para meter uno se baja desde la
# raíz, eligiendo lado, hasta dar con un hueco. Y recorriendo izquierda, nodo, derecha salen en orden.
class Nodo:
    def __init__(self, clave):
        self.clave = clave
        self.izq = None
        self.der = None


def inserta(t, k):
    if t is None:
        return Nodo(k)
    if k < t.clave:
        t.izq = inserta(t.izq, k)
    else:
        t.der = inserta(t.der, k)
    return t


def recorre(t):
    if t is None:
        return
    recorre(t.izq)
    orden.append(t.clave)
    recorre(t.der)


n = int(input())
raiz = None
for k in map(int, input().split()):
    raiz = inserta(raiz, k)
orden = []
recorre(raiz)
print(*orden)
