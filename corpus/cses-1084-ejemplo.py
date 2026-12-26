"""---
titulo: Pisos y solicitantes
problema: https://cses.fi/problemset/task/1084
original: Apartments
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  quiere: lista  # 1d fija list
  piso: lista  # 1d fija list
entrada: |
  5 4 5
  60 45 80 60 72
  30 60 75 84
salida: |
  3
---"""
# Con las dos listas ordenadas, dos punteros: avanza el que se queda corto.
n, m, k = map(int, input().split())
quiere = sorted(map(int, input().split()))
piso = sorted(map(int, input().split()))
i = j = dados = 0
while i < n and j < m:
    if piso[j] < quiere[i] - k:             # demasiado pequeño para todos los que quedan
        j += 1
    elif piso[j] > quiere[i] + k:
        i += 1
    else:
        dados += 1
        i += 1
        j += 1
print(dados)
