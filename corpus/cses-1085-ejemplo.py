"""---
titulo: Repartir una lista en k tramos
problema: https://cses.fi/problemset/task/1085
original: Array Division
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  5 3
  2 4 7 3 5
salida: |
  8
---"""
# Se busca la respuesta: ¿se puede sin que ningún tramo pase de m? Si se puede con m, también con más.
def cabe(m):
    tramos, suma = 1, 0
    for x in a:
        if suma + x > m:
            tramos += 1
            suma = 0
        suma += x
    return tramos <= k


n, k = map(int, input().split())
a = list(map(int, input().split()))
lo, hi = max(a), sum(a)
while lo < hi:
    mid = (lo + hi) // 2
    if cabe(mid):
        hi = mid
    else:
        lo = mid + 1
print(lo)
