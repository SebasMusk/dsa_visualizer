"""---
titulo: Todos los anagramas
problema: https://cses.fi/problemset/task/1622
original: Creating Strings
tema: completa
nivel: 1
autor: ejemplo
vistas:
  palabras: lista  # crece set textos
entrada: |
  casa
salida: |
  12
  aacs
  aasc
  acas
  acsa
  asac
  asca
  caas
  casa
  csaa
  saac
  saca
  scaa
---"""
# permutations cambia las letras de sitio de todas las maneras. Si hay letras iguales salen palabras repetidas, que el set quita; y sorted las deja en orden alfabético.
from itertools import permutations

s = input()
palabras = set()
for letras in permutations(s):
    palabras.add("".join(letras))
print(len(palabras))
for p in sorted(palabras):
    print(p)
