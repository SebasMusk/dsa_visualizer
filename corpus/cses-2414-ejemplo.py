"""---
titulo: De las sumas por parejas, los números
problema: https://cses.fi/problemset/task/2414
original: List of Sums
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  sumas: lista  # 1d fija list
  quedan: mapa  # map mapa
  lista: lista  # 1d crece list
entrada: |
  4
  9 5 12 6 8 11
salida: |
  1 4 5 7
---"""
# Si a, b y c son los tres más pequeños, la menor suma es a + b y la siguiente a + c. La de b + c puede ser cualquiera de las que siguen: se prueban, y con ella sale a. Después, la
# menor suma que queda sin explicar es siempre a más un número nuevo.
from collections import Counter

def prueba(bc):
    a = (sumas[0] + sumas[1] - bc) // 2
    if a < 1 or 2 * a + bc != sumas[0] + sumas[1]:
        return []
    quedan = Counter(sumas)
    lista = [a]
    for s in sumas:
        if quedan[s] == 0:                      # ya está explicada
            continue
        nuevo = s - a
        for y in lista:
            if quedan[y + nuevo] == 0:
                return []
            quedan[y + nuevo] -= 1
        lista.append(nuevo)
    return lista

n = int(input())
sumas = sorted(map(int, input().split()))
for i in range(2, n):
    lista = prueba(sumas[i])
    if lista:
        print(*lista)
        break
