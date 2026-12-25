"""---
titulo: Cuántas cadenas salen reordenando letras
problema: https://cses.fi/problemset/task/1715
original: Creating Strings II
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  fact: lista  # 1d list
  veces: mapa  # map mapa
entrada: |
  aabac
salida: |
  20
---"""
# n! órdenes, pero cambiar entre sí dos letras iguales no hace nada: se divide por el factorial de cada cantidad.
MOD = 10 ** 9 + 7
s = input()
fact = [1] * (len(s) + 1)
for i in range(1, len(s) + 1):
    fact[i] = fact[i - 1] * i % MOD
veces = {}
for letra in s:
    veces[letra] = veces.get(letra, 0) + 1
total = fact[len(s)]
for letra in veces:
    total = total * pow(fact[veces[letra]], MOD - 2, MOD) % MOD
print(total)
