"""---
titulo: Ponerle sentido a las calles sin que haya vueltas
problema: https://cses.fi/problemset/task/1756
original: Acyclic Graph Edges
tema: dirigidos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  5 6
  2 1
  3 5
  4 2
  5 2
  3 1
  4 5
salida: |
  1 2
  3 5
  2 4
  2 5
  1 3
  4 5
---"""
# Si todas van del número menor al mayor, siguiendo flechas el número solo sube: no se puede volver al mismo sitio.
n, m = map(int, input().split())
for _ in range(m):
    a, b = map(int, input().split())
    print(min(a, b), max(a, b))
