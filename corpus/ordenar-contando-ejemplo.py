"""---
titulo: Ordenar contando
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  cuenta: lista  # 1d cuenta list
  ordenada: lista  # 1d crece list
entrada: |
  9
  3 1 4 1 5 2 3 5 3
salida: |
  1 1 2 3 3 3 4 5 5
---"""
# Si los números son pequeños no hace falta comparar: basta con contar cuántos hay de cada uno.
n = int(input())
a = list(map(int, input().split()))
cuenta = [0] * (max(a) + 1)
for x in a:
    cuenta[x] += 1
ordenada = []
for x in range(len(cuenta)):
    for _ in range(cuenta[x]):
        ordenada.append(x)
print(*ordenada)
