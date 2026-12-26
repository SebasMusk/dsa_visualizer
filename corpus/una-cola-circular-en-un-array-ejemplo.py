"""---
titulo: Una cola circular en un array
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  cola.datos: lista  # clase:Cola 1d list
  orden: lista  # 1d list no_enteros
entrada: |
  4 10
  mete 5
  mete 8
  mete 2
  saca
  mete 7
  mete 1
  mete 6
  saca
  saca
  mete 9
salida: |
  5
  llena
  8
  2
---"""
# Con sitio para k, al llegar al final del array se vuelve al principio: (i + 1) % k. Así no hay que mover
# nada.
class Cola:
    def __init__(self, k):
        self.datos = [0] * k
        self.primero = 0
        self.cuantos = 0

    def mete(self, x):
        if self.cuantos == len(self.datos):
            return False
        self.datos[(self.primero + self.cuantos) % len(self.datos)] = x
        self.cuantos += 1
        return True

    def saca(self):
        x = self.datos[self.primero]
        self.primero = (self.primero + 1) % len(self.datos)
        self.cuantos -= 1
        return x


k, q = map(int, input().split())
cola = Cola(k)
for _ in range(q):
    orden = input().split()
    if orden[0] == "mete":
        if not cola.mete(int(orden[1])):
            print("llena")
    elif cola.cuantos == 0:
        print("vacía")
    else:
        print(cola.saca())
