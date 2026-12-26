"""---
titulo: Ordenar en dos rondas de intercambios a la vez
problema: https://cses.fi/problemset/task/1698
original: Swap Round Sorting
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  x: funcional  # 1d fija leida list salta todos_saltan
  rondas: cubetas  # 2d fila_crece filas_enteras weighted_adj
  visto: lista  # 1d list no_enteros
  ciclo: lista  # 1d crece list
entrada: |
  7
  4 7 3 6 2 1 5
salida: |
  2
  2
  1 6
  2 5
  2
  4 6
  7 5
---"""
# Una permutación son ciclos, y girar un ciclo un puesto es lo mismo que darle la vuelta dos veces: cada
# vuelta son intercambios que no se pisan. Por eso siempre bastan dos rondas; y una, si cada uno está en
# el sitio del otro.
n = int(input())
x = [0] + list(map(int, input().split()))
rondas = [[], []]
visto = [False] * (n + 1)
de_dos = True                               # ¿son todos los ciclos de uno o de dos?
for i in range(1, n + 1):
    ciclo = []
    j = i
    while not visto[j]:
        visto[j] = True
        ciclo.append(j)
        j = x[j]
    if len(ciclo) > 2:
        de_dos = False
    for ronda in (0, 1):
        a, b = ronda, len(ciclo) - 1
        while a < b:
            rondas[ronda].append((ciclo[a], ciclo[b]))
            a += 1
            b -= 1
cuantas = 0 if not rondas[0] else 1 if de_dos else 2
print(cuantas)
for ronda in rondas[:cuantas]:
    print(len(ronda))
    for a, b in ronda:
        print(a, b)
