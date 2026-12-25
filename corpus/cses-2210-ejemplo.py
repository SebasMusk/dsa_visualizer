"""---
titulo: Cuadrículas distintas aunque se giren
problema: https://cses.fi/problemset/task/2210
original: Counting Grids
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  4
salida: |
  16456
---"""
# Burnside: el número de dibujos distintos es la media de los que no cambian con cada giro. Al girar, las casillas dan vueltas
# en grupos, y para que nada cambie cada grupo tiene que ser de un solo color.
MOD = 10**9 + 7
n = int(input())
casillas = n * n
cuarto = (casillas + 3) // 4            # grupos al girar un cuarto de vuelta: de cuatro en cuatro, y el centro
media = (casillas + 1) // 2             # con media vuelta: de dos en dos, y el centro
total = 0
for grupos in (casillas, cuarto, media, cuarto):
    total += pow(2, grupos, MOD)        # cada grupo, del color que sea
print(total * pow(4, MOD - 2, MOD) % MOD)
