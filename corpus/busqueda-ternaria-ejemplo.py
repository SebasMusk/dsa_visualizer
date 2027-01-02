"""---
titulo: Búsqueda ternaria
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  casas: lista  # 1d fija list
entrada: |
  4
  3 18 7 11
salida: |
  10 8
---"""
# Una función que baja y luego sube: comparando dos puntos del medio se sabe qué tercio no puede tener el mínimo.
n = int(input())
casas = list(map(int, input().split()))

def coste(x):                           # la distancia de x a la casa más lejana
    return max(abs(x - c) for c in casas)

lo, hi = min(casas), max(casas)
while hi - lo > 2:
    m1 = lo + (hi - lo) // 3
    m2 = hi - (hi - lo) // 3
    if coste(m1) <= coste(m2):
        hi = m2
    else:
        lo = m1
mejor = min(range(lo, hi + 1), key=coste)
print(mejor, coste(mejor))
