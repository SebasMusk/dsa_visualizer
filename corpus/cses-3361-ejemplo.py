"""---
titulo: Dos prefijos con la media más alta
problema: https://cses.fi/problemset/task/3361
original: Two Array Average
tema: ordenar
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  b: lista  # 1d fija list
entrada: |
  4
  3 7 5 1
  2 4 9 3
salida: |
  2 3
---"""
# Se parte de una media cualquiera. Quitándosela a todos, el prefijo que más suma de cada lista es el que
# más la mejora: con esos dos sale otra más alta, y se repite. Cuando ya no sube, es la mejor.
def mejor(v, media):                        # hasta dónde llega el prefijo, y cuánto suma
    hasta, suma, gana, total = 1, 0, -1e18, 0
    for i in range(n):
        suma += v[i]
        extra = suma - media * (i + 1)      # lo que le saca a la media
        if extra > gana:
            gana = extra
            hasta = i + 1
            total = suma
    return hasta, total


n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
media = 0
while True:
    k, suma_a = mejor(a, media)
    m, suma_b = mejor(b, media)
    nueva = (suma_a + suma_b) / (k + m)
    if nueva <= media * (1 + 1e-12):
        break
    media = nueva
print(k, m)
