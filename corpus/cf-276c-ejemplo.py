"""---
titulo: Los más grandes, donde más se pregunta
problema: https://codeforces.com/problemset/problem/276/C
original: Little Girl and Maximum Sum
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  veces: lista  # 1d cuenta list mengua ordena
entrada: |
  5 3
  4 1 7 2 5
  1 3
  2 4
  3 3
salida: |
  37
---"""
# Con una lista de diferencias se cuenta en cuántas preguntas entra cada sitio. El que más entra se queda
# el número más grande, el siguiente, el segundo…
n, q = map(int, input().split())
a = sorted(map(int, input().split()))
veces = [0] * (n + 1)
for _ in range(q):
    l, r = map(int, input().split())
    veces[l - 1] += 1
    veces[r] -= 1
for i in range(1, n):
    veces[i] += veces[i - 1]
veces.pop()
veces.sort()
total = 0
for i in range(n):
    total += a[i] * veces[i]
print(total)
