"""---
titulo: Desde cualquier ciudad a cualquier otra
problema: https://cses.fi/problemset/task/1682
original: Flight Routes Check
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  ida: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vuelta: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  visitados: lista  # 1d crece set
  pila: pila  # 1d crece list mengua solo_el_final
  desde: lista  # 1d fija set
  hasta: lista  # 1d fija set
  mal: lista  # list textos
entrada: |
  4 5
  1 2
  2 3
  3 1
  1 4
  3 4
salida: |
  NO
  4 1
---"""
# Basta con mirar la ciudad 1: tiene que llegar a todas y todas a ella. Lo segundo es lo mismo con las flechas al revés.
n, m = map(int, input().split())
ida = [[] for _ in range(n + 1)]
vuelta = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ida[a].append(b)
    vuelta[b].append(a)

def alcanza(adj):
    visitados = {1}
    pila = [1]
    while pila:
        u = pila.pop()
        for v in adj[u]:
            if v not in visitados:
                visitados.add(v)
                pila.append(v)
    return visitados

desde, hasta = alcanza(ida), alcanza(vuelta)
mal = [f"NO\n1 {u}" for u in range(1, n + 1) if u not in desde]
mal += [f"NO\n{u} 1" for u in range(1, n + 1) if u not in hasta]
print(mal[0] if mal else "YES")
