"""---
titulo: Los divisores de un número, por parejas
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  bajos: lista  # 1d crece list
  altos: lista  # 1d crece list
entrada: |
  36
salida: |
  1 2 3 4 6 9 12 18 36
---"""
# Los divisores van por parejas, d y x / d: basta con mirar hasta la raíz de x.
x = int(input())
bajos, altos = [], []
d = 1
while d * d <= x:
    if x % d == 0:
        bajos.append(d)
        if d * d != x:
            altos.append(x // d)
    d += 1
print(*bajos, *reversed(altos))
