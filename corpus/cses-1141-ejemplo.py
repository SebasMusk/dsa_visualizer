"""---
titulo: Ventana sin repetidos
problema: https://cses.fi/problemset/task/1141
original: Playlist
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  k: lista  # 1d fija list
  vistos: lista  # 1d crece set
entrada: |
  8
  1 2 1 3 2 7 4 2
salida: |
  5
---"""
# La ventana crece por la derecha. Si la que entra ya estaba dentro, se van quitando por la izquierda hasta que deje de estar. Ningún puntero vuelve atrás, así que en total
# son 2n pasos.
n = int(input())
k = list(map(int, input().split()))
vistos = set()
izq = mejor = 0
for der in range(n):
    while k[der] in vistos:
        vistos.remove(k[izq])
        izq += 1
    vistos.add(k[der])
    mejor = max(mejor, der - izq + 1)
print(mejor)
