"""---
titulo: Quitar piedras hasta que no haya dos iguales seguidas
problema: https://codeforces.com/problemset/problem/266/A
original: Stones on the Table
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  s: texto  # fija str texto
entrada: |
  8
  RRGBBBRG
salida: |
  3
---"""
# De cada fila de piedras iguales tiene que quedar una. Sobra cada piedra que es como la de antes.
n = int(input())
s = input()
sobran = 0
for i in range(1, n):
    if s[i] == s[i - 1]:
        sobran += 1
print(sobran)
