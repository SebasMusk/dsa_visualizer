"""---
titulo: La racha más larga
problema: https://cses.fi/problemset/task/1069
original: Repetitions
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  s: texto  # fija str texto
entrada: |
  ATTCGGGA
salida: |
  3
---"""
# Se recorre el texto una vez, contando cuántas letras iguales van seguidas.
s = input()
racha = mejor = 1
for i in range(1, len(s)):
    if s[i] == s[i - 1]:
        racha += 1
    else:
        racha = 1
    mejor = max(mejor, racha)
print(mejor)
