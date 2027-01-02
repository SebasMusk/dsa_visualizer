"""---
titulo: El próximo año con todas las cifras distintas
problema: https://codeforces.com/problemset/problem/271/A
original: Beautiful Year
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  cifras: lista  # 1d no_enteros set
entrada: |
  2008
salida: |
  2013
---"""
# Se va año a año. Un set se queda con las cifras sin repetir: si son cuatro, ya está.
y = int(input()) + 1
cifras = set(str(y))
while len(cifras) < 4:
    y += 1
    cifras = set(str(y))
print(y)
