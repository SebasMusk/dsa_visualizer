"""---
titulo: La subsecuencia más larga de números seguidos
problema: https://codeforces.com/problemset/problem/977/F
original: Consecutive Subsequence
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  largo: mapa  # map mapa
entrada: |
  8
  3 6 4 7 5 4 8 6
salida: |
  4
  1 3 5 8
---"""
# largo[x]: cuánto mide la mejor que acaba en el valor x. Cada x que llega alarga la que acababa en x - 1.
n = int(input())
a = list(map(int, input().split()))
largo = {}
fin = a[0]
for x in a:
    largo[x] = largo.get(x - 1, 0) + 1
    if largo[x] > largo[fin]:
        fin = x
print(largo[fin])
toca = fin - largo[fin] + 1                 # con el final y el largo se sabe dónde empieza
for i in range(n):
    if a[i] == toca:
        print(i + 1, end=" ")
        toca += 1
print()
