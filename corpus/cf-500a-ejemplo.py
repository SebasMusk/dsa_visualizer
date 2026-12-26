"""---
titulo: Portales que solo van hacia delante
problema: https://codeforces.com/problemset/problem/500/A
original: New Year Transportation
tema: dirigidos
nivel: 1
autor: ejemplo
vistas:
  salta: lista  # 1d fija list
entrada: |
  9 7
  2 3 1 2 3 1 1 1
salida: |
  YES
---"""
# De cada celda sale un solo portal, y siempre hacia delante: se salta de uno en otro hasta llegar a la
# que se busca o pasarse.
n, meta = map(int, input().split())
salta = [0] + list(map(int, input().split()))
i = 1
while i < meta:
    i += salta[i]
print("YES" if i == meta else "NO")
