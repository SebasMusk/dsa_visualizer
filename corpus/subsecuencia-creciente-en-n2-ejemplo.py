"""---
titulo: Subsecuencia creciente, en n²
tema: dp
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  largo: lista  # 1d list
entrada: |
  7
  7 3 5 3 6 2 9
salida: |
  4
---"""
# largo[i]: la más larga que acaba en a[i]. Se alarga la mejor de las que acaban en uno menor.
n = int(input())
a = list(map(int, input().split()))
largo = [1] * n
for i in range(n):
    for j in range(i):
        if a[j] < a[i]:
            largo[i] = max(largo[i], largo[j] + 1)
print(max(largo))
