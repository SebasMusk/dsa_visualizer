"""---
titulo: Antenas para todos los pueblos
problema: https://codeforces.com/problemset/problem/702/C
original: Cellular Network
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  pueblo: lista  # 1d fija list
  antena: lista  # 1d fija list seguidos
entrada: |
  6 3
  1 4 6 10 15 16
  3 9 13
salida: |
  3
---"""
# Todo viene ordenado, así que la antena más cercana a cada pueblo nunca queda antes que la del anterior:
# j solo avanza.
n, m = map(int, input().split())
pueblo = list(map(int, input().split()))
antena = list(map(int, input().split()))
radio = j = 0
for x in pueblo:
    while j + 1 < m and abs(antena[j + 1] - x) <= abs(antena[j] - x):
        j += 1
    radio = max(radio, abs(antena[j] - x))
print(radio)
