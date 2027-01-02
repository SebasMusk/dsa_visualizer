"""---
titulo: Reordenar para que sea palíndromo
problema: https://cses.fi/problemset/task/1755
original: Palindrome Reorder
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  cnt: lista  # 1d cuenta list
entrada: |
  DACABACB
salida: |
  NO SOLUTION
---"""
# Cada letra pone la mitad de sus copias a cada lado; solo una puede ser impar, y va en el centro.
s = input()
cnt = [0] * 26
for c in s:
    cnt[ord(c) - ord("A")] += 1
mitad = centro = ""
for k in range(26):
    letra = chr(ord("A") + k)
    if cnt[k] % 2 == 1:
        centro += letra
    mitad += letra * (cnt[k] // 2)
if len(centro) > 1:
    print("NO SOLUTION")
else:
    print(mitad + centro + mitad[::-1])
