"""---
titulo: Cuántos planetas se visitan
problema: https://cses.fi/problemset/task/1751
original: Planets Cycles
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  sig: funcional  # 1d al_padre fija leida list salta todos_saltan
  cuenta: lista  # 1d list
  paso: lista  # 1d list
  viaje: pila  # 1d crece list mengua solo_el_final
entrada: |
  8
  2 4 3 5 2 3 6 7
salida: |
  4 3 1 3 3 2 3 4
---"""
# Siguiendo las flechas siempre se acaba en un ciclo. Todos los de un ciclo cuentan lo que mide; los que
# caen en él, uno más que el siguiente.
n = int(input())
sig = [0] + list(map(int, input().split()))
cuenta = [0] * (n + 1)
paso = [0] * (n + 1)                        # en qué momento de este viaje se ha pisado
for s in range(1, n + 1):
    if cuenta[s]:
        continue
    viaje = []
    u = s
    while paso[u] == 0:
        viaje.append(u)
        paso[u] = len(viaje)
        u = sig[u]
    if cuenta[u] == 0:                      # el viaje se ha mordido la cola en u: ciclo nuevo
        largo = len(viaje) - paso[u] + 1
        for _ in range(largo):
            cuenta[viaje.pop()] = largo
    while viaje:
        v = viaje.pop()
        cuenta[v] = cuenta[sig[v]] + 1
print(*cuenta[1:])
