"""---
titulo: Un vector por dentro: crecer al doble
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  v.datos: lista  # clase:Vector 1d list no_enteros
  nuevo: lista  # 1d list no_enteros
entrada: |
  6
  4 8 1 9 3 7
salida: |
  6 8 7
---"""
# Un array no puede crecer: cuando se llena, se pide otro del doble y se copia todo. Parece caro, pero cada copia grande se reparte entre todos los push que la han hecho falta:
# al final sale a dos o tres copias por elemento. Las listas de Python son esto mismo.
class Vector:
    def __init__(self):
        self.datos = [None]
        self.hay = 0
        self.copias = 0

    def push(self, x):
        caben = len(self.datos)
        if self.hay == caben:
            nuevo = [None] * (2 * caben)
            for i in range(self.hay):
                nuevo[i] = self.datos[i]
            self.copias += self.hay
            self.datos = nuevo
        self.datos[self.hay] = x
        self.hay += 1


n = int(input())
v = Vector()
for x in map(int, input().split()):
    v.push(x)
print(v.hay, len(v.datos), v.copias)
