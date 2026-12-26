"""---
titulo: El cartero: circuito de Euler
problema: https://cses.fi/problemset/task/1691
original: Mail Delivery
tema: flujos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d fila_borra fila_crece fila_mengua list recorre_fila vecinos
  vecinos: lista  # 1d set
  pila: pila  # 1d crece list mengua solo_el_final
  circuito: lista  # 1d crece list
entrada: |
  6 8
  1 2
  1 3
  2 3
  2 4
  2 6
  3 5
  3 6
  4 5
salida: |
  1 3 6 2 4 5 3 2 1
---"""
# Hierholzer: se avanza sin repetir calle hasta quedarse atascado, y entonces se va apuntando el camino de
# vuelta. Solo se puede si de cada cruce sale un número par de calles y todas están conectadas.
n, m = map(int, input().split())
adj = [set() for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].add(b)
    adj[b].add(a)
circuito = []
if all(len(vecinos) % 2 == 0 for vecinos in adj):
    pila = [1]
    while pila:
        u = pila[-1]
        if adj[u]:
            v = adj[u].pop()
            adj[v].remove(u)
            pila.append(v)
        else:
            circuito.append(u)
            pila.pop()
if len(circuito) == m + 1:
    print(*circuito)
else:
    print("IMPOSSIBLE")
