"""---
titulo: Cuántas veces hay que barajar para volver al principio
problema: https://cses.fi/problemset/task/3398
original: Permutation Rounds
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  p: funcional  # 1d fija leida list salta todos_saltan
  visto: lista  # 1d list no_enteros
  alta: mapa  # map mapa
entrada: |
  8
  3 1 2 5 4 7 8 6
salida: |
  6
---"""
# La permutación son ciclos, y cada uno vuelve a su sitio cada vez que se dan tantas vueltas como mide:
# hace falta el mínimo común múltiplo de todos. Como es enorme, se guarda por primos: de cada uno, la
# potencia más alta.
n = int(input())
p = [0] + list(map(int, input().split()))
visto = [False] * (n + 1)
alta = {}                                   # primo → la mayor potencia suya que divide a algún ciclo
for i in range(1, n + 1):
    largo, j = 0, i
    while not visto[j]:
        visto[j] = True
        largo += 1
        j = p[j]
    d = 2
    while largo > 1:
        q = 1
        while largo % d == 0:
            largo //= d
            q *= d
        if q > 1:
            alta[d] = max(alta.get(d, 1), q)
        d += 1
veces = 1
for q in alta.values():
    veces = veces * q % (10**9 + 7)
print(veces)
