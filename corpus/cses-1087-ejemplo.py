"""---
titulo: La cadena más corta que no aparece
problema: https://cses.fi/problemset/task/1087
original: Shortest Subsequence
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  vistas: lista  # 1d crece no_enteros set
entrada: |
  ACCTGATTCGA
salida: |
  GGC
---"""
# Se espera a que salgan las cuatro letras: la última en salir es la que obliga a llegar más lejos. Se
# apunta esa y se empieza de cero. Al final, una de las que falten.
s = input()
res = ""
vistas = set()
for c in s:
    vistas.add(c)
    if len(vistas) == 4:
        res += c
        vistas.clear()
for c in "ACGT":
    if c not in vistas:
        res += c
        break
print(res)
