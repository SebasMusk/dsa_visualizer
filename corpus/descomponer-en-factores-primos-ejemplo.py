"""---
titulo: Descomponer en factores primos
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  factores: lista  # 1d crece list
entrada: |
  360
salida: |
  2 2 2 3 3 5
---"""
# Se prueba a dividir por 2, 3, 4… hasta la raíz. Si al final queda algo mayor que 1, es primo.
n = int(input())
factores = []
d = 2
while d * d <= n:
    while n % d == 0:
        factores.append(d)
        n //= d
    d += 1
if n > 1:
    factores.append(n)
print(*factores)
