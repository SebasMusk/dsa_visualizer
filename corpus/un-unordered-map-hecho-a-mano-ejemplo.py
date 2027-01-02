"""---
titulo: Un unordered_map hecho a mano
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d list no_enteros
entrada: |
  9
  + 7 1
  + 12 5
  + 3 8
  + 2 6
  ? 12
  - 7
  ? 7
  + 12 9
  ? 12
salida: |
  5
  no
  9
---"""
# La clave dice en qué casilla va: clave % M. Las que caen en la misma cuelgan de ella en una lista enlazada, que será corta si hay bastantes casillas: así buscar, poner y quitar
# cuestan un puñado de pasos, haya los que haya. Los diccionarios de Python se parecen mucho a esto.
class Nodo:
    def __init__(self, clave, valor, sig):
        self.clave = clave
        self.valor = valor
        self.sig = sig


M = 5                                       # en serio, un primo más grande que lo que se vaya a guardar
tabla = [None] * M


def busca(clave):
    p = tabla[clave % M]
    while p and p.clave != clave:
        p = p.sig
    return p


def pon(clave, valor):
    p = busca(clave)
    if p:
        p.valor = valor
    else:
        tabla[clave % M] = Nodo(clave, valor, tabla[clave % M])


def quita(clave):
    p = tabla[clave % M]
    if p and p.clave == clave:              # es el primero: ahora lo es el siguiente
        tabla[clave % M] = p.sig
        return
    while p and p.sig:
        if p.sig.clave == clave:
            p.sig = p.sig.sig
            return
        p = p.sig


for _ in range(int(input())):
    que, *x = input().split()
    x = list(map(int, x))
    if que == "+":
        pon(x[0], x[1])
    elif que == "-":
        quita(x[0])
    else:
        p = busca(x[0])
        print(p.valor if p else "no")
