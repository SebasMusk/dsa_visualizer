"""---
titulo: Lista enlazada: poner y quitar por posición
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d list no_enteros
entrada: |
  7
  pon 0 5
  pon 1 8
  pon 1 6
  pon 3 9
  quita 0
  pon 2 7
  quita 1
salida: |
  6 7 9
---"""
# Para poner o quitar en la posición k hay que pararse en el nodo anterior y cambiar su puntero.
class Nodo:
    def __init__(self, valor, sig=None):
        self.valor = valor
        self.sig = sig


cabeza = Nodo(0)                            # un nodo de mentira: así el primero no es un caso aparte
for _ in range(int(input())):
    orden, k, *x = input().split()
    antes = cabeza
    for _ in range(int(k)):
        antes = antes.sig
    if orden == "pon":
        antes.sig = Nodo(int(x[0]), antes.sig)
    else:
        antes.sig = antes.sig.sig
p = cabeza.sig
while p:
    print(p.valor, end=" ")
    p = p.sig
print()
