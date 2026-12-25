"""---
titulo: Unir archivos: Huffman
problema: https://cses.fi/problemset/task/1161
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  heap: monticulo  # 1d heapq list
entrada: |
  5
  4 3 7 1 5
salida: |
  44
---"""
from heapq import heapify, heappop, heappush

n = int(input())
heap = list(map(int, input().split()))
heapify(heap)
coste = 0
while len(heap) > 1:
    a = heappop(heap)
    b = heappop(heap)
    coste += a + b
    heappush(heap, a + b)
print(coste)
