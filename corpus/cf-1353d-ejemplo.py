"""---
titulo: Rellenar siempre el hueco más largo
problema: https://codeforces.com/problemset/problem/1353/D
original: Constructing the Array
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  pq: monticulo  # 2d heapq parejas tuple_list
entrada: |
  1
  8
salida: |
  5 3 6 1 7 2 4 8
---"""
# En la cola de prioridad están los huecos: sale el más largo y, si empatan, el de más a la izquierda. El
# número va en medio, y a los lados quedan dos huecos más pequeños.
from heapq import heappush, heappop

for _ in range(int(input())):
    n = int(input())
    a = [0] * n
    pq = [(-n, 0)]                          # (-largo, dónde empieza)
    for i in range(1, n + 1):
        largo, ini = heappop(pq)
        fin = ini - largo - 1
        m = (ini + fin) // 2
        a[m] = i
        if m > ini:
            heappush(pq, (ini - m, ini))
        if m < fin:
            heappush(pq, (m - fin, m + 1))
    print(*a)
