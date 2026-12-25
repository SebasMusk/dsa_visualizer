"""---
titulo: Farolas que alumbran toda la calle
problema: https://codeforces.com/problemset/problem/492/B
original: Vanya and Lanterns
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  farolas: lista  # 1d fija list
entrada: |
  6 20
  14 2 9 17 5 14
salida: |
  3
---"""
# El hueco entre dos farolas lo alumbran a medias; el de cada punta de la calle, una sola.
n, calle = map(int, input().split())
farolas = sorted(map(int, input().split()))
radio = max(farolas[0], calle - farolas[-1])
for i in range(1, n):
    radio = max(radio, (farolas[i] - farolas[i - 1]) / 2)
print(radio)
