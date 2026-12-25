"""---
titulo: De cuántas formas se parte un polígono en triángulos
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d cuenta list
entrada: |
  7
salida: |
  42
---"""
# El triángulo que se apoya en un lado fijo tiene la punta en cualquier otro vértice, y deja un polígono a cada lado. Se prueban todas las puntas y se
# multiplica lo que sale de cada uno: son los números de Catalan.
n = int(input())
formas = [0, 0, 1] + [0] * (n - 2)              # con dos lados no hay nada que partir: una manera
for lados in range(3, n + 1):
    for i in range(2, lados):
        formas[lados] += formas[i] * formas[lados + 1 - i]
print(formas[n])
