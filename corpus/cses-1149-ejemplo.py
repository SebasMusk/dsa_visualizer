"""---
titulo: Cuántas cadenas distintas salen quitando letras
problema: https://cses.fi/problemset/task/1149
original: Distinct Subsequences
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  antes: mapa  # map mapa
entrada: |
  abacba
salida: |
  47
---"""
# Detrás de cada una de las que había se puede poner la letra nueva, o no: el doble. Pero las que ya acababan en esa letra salen
# repetidas, y son tantas como había antes de la última vez que apareció.
MOD = 10**9 + 7
s = input()
antes = {}                      # letra → cuántas había justo antes de su última aparición
total = 1                       # la vacía
for c in s:
    repetidas = antes.get(c, 0)
    antes[c] = total
    total = (2 * total - repetidas) % MOD
print((total - 1) % MOD)        # sin contar la vacía
