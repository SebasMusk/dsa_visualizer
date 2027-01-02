"""---
titulo: Máximo común divisor: Euclides
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  252 198
salida: |
  mcd 18
  mcm 2772
---"""
# mcd(a, b) = mcd(b, a % b): lo que divide a los dos divide también al resto. Acaba en muy pocos pasos.
def mcd(a, b):
    if b == 0:
        return a
    return mcd(b, a % b)


a, b = map(int, input().split())
d = mcd(a, b)
print("mcd", d)
print("mcm", a // d * b)
