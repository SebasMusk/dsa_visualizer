"""---
titulo: Números casi de la suerte
problema: https://codeforces.com/problemset/problem/110/A
original: Nearly Lucky Number
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  n: texto  # fija str texto
entrada: |
  4070744
salida: |
  NO
---"""
# Primero se cuentan las cifras que son un 4 o un 7. Después se mira si esa cuenta se escribe también solo con cuatros y sietes.
n = input()
cuantas = 0
for c in n:
    if c in "47":
        cuantas += 1
bien = True
for c in str(cuantas):
    if c not in "47":
        bien = False
print("YES" if bien else "NO")
