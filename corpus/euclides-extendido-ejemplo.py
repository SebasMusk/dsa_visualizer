"""---
titulo: Euclides extendido
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  30 21
salida: |
  3 -2 3
---"""
# Además del mcd, busca x e y tales que a·x + b·y = mcd. Se sacan de las de la llamada siguiente.
def extendido(a, b):
    if b == 0:
        return a, 1, 0
    d, x, y = extendido(b, a % b)
    return d, y, x - a // b * y

a, b = map(int, input().split())
d, x, y = extendido(a, b)
print(d, x, y)
