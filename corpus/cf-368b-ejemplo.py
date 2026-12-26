"""---
titulo: Cuántos distintos hay desde aquí hasta el final
problema: https://codeforces.com/problemset/problem/368/B
original: Sereja and Suffixes
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  distintos: lista  # 1d list
  vistos: lista  # 1d crece set
entrada: |
  8 3
  4 1 7 1 4 2 7 2
  1
  4
  7
salida: |
  4
  4
  2
---"""
# De derecha a izquierda se van metiendo en un set: su tamaño al pasar por i es la respuesta para i.
n, m = map(int, input().split())
a = list(map(int, input().split()))
distintos = [0] * n
vistos = set()
for i in range(n - 1, -1, -1):
    vistos.add(a[i])
    distintos[i] = len(vistos)
for _ in range(m):
    l = int(input())
    print(distintos[l - 1])
