"""---
titulo: Cuadrículas distintas aunque se giren
problema: https://cses.fi/problemset/task/2210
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
quieta = pow(2, casillas, MOD)                          # sin girar: cada casilla va por libre
cuarto = pow(2, (casillas + 3) // 4, MOD)               # un cuarto de vuelta: de cuatro en cuatro, y el centro
media = pow(2, (casillas + 1) // 2, MOD)                # media vuelta: de dos en dos, y el centro
total = quieta + 2 * cuarto + media
print(total * pow(4, MOD - 2, MOD) % MOD)
