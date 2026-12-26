"""---
titulo: Contar palabras con un map
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  veces: mapa  # map mapa
entrada: |
  7
  sol mar sol luna mar sol rio
salida: |
  sol 3
---"""
# Un diccionario guarda, para cada palabra, cuántas veces ha salido. Se mira en orden alfabético: en caso de empate, gana la primera que se encuentra.
n = int(input())
veces = {}
for s in input().split():
    veces[s] = veces.get(s, 0) + 1
mejor = ""
for s in sorted(veces):
    if not mejor or veces[s] > veces[mejor]:
        mejor = s
print(mejor, veces[mejor])
