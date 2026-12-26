"""---
titulo: Máquinas de una fábrica: buscar la respuesta
problema: https://cses.fi/problemset/task/1620
original: Factory Machines
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  k: lista  # 1d fija list
entrada: |
  3 7
  3 2 5
salida: |
  8
---"""
# Cuanto más tiempo, más productos: si con x llega, con más también. Entonces la respuesta se busca por
# mitades, como en una lista ordenada, y solo hay que saber contar cuántos se hacen en un tiempo dado.
def llega(x):
    hechas = 0
    for tarda in k:
        hechas += x // tarda
        if hechas >= t:
            return True
    return False


n, t = map(int, input().split())
k = list(map(int, input().split()))
lo, hi, ans = 0, t * min(k), -1             # como mucho, lo que tarda la más rápida ella sola
while lo <= hi:
    mid = (lo + hi) // 2
    if llega(mid):
        ans = mid
        hi = mid - 1
    else:
        lo = mid + 1
print(ans)
