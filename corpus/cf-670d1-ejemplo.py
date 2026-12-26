"""---
titulo: Cuántas galletas salen, con un poco de magia
problema: https://codeforces.com/problemset/problem/670/D1
original: Magic Powder - 1
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  gasta: lista  # 1d fija list
  tiene: lista  # 1d fija list
entrada: |
  3 4
  2 1 3
  7 5 8
salida: |
  3
---"""
# ¿Salen c galletas? Se suma lo que falta de cada ingrediente y se mira si la magia lo cubre. Si salen c,
# también salen menos: búsqueda binaria en la respuesta.
def salen(c):
    falta = 0
    for i in range(n):
        falta += max(0, gasta[i] * c - tiene[i])
    return falta <= k


n, k = map(int, input().split())
gasta = list(map(int, input().split()))
tiene = list(map(int, input().split()))
lo, hi = 0, 2000                            # con tan pocos gramos no puede haber más
while lo < hi:
    c = (lo + hi + 1) // 2
    if salen(c):
        lo = c
    else:
        hi = c - 1
print(lo)
