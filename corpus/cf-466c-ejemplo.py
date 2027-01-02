"""---
titulo: Partir en tres trozos que sumen lo mismo
problema: https://codeforces.com/problemset/problem/466/C
original: Number of Ways
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  7
  2 1 -1 0 2 1 1
salida: |
  3
---"""
# Cada trozo tiene que sumar un tercio. En cada sitio en el que se llevan dos tercios se puede hacer el
# segundo corte, y el primero, en cualquiera de los de antes en los que se llevaba uno.
n = int(input())
a = list(map(int, input().split()))
total = sum(a)
llevo = unos = maneras = 0
if total % 3 == 0:
    for i in range(n - 1):                  # el último trozo no puede quedarse vacío
        llevo += a[i]
        if llevo == total // 3 * 2:
            maneras += unos
        if llevo == total // 3:
            unos += 1
print(maneras)
