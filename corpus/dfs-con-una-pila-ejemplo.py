"""---
titulo: DFS con una pila
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # fila_crece map mapa_listas recorre_fila vecinos
  pila: pila  # 1d crece list mengua solo_el_final
  visto: lista  # 1d list no_enteros
  orden: lista  # 1d crece list
entrada: |
  7 7
  1 2
  1 3
  2 4
  2 5
  3 6
  5 7
  6 7
salida: |
  1 2 4 5 7 6 3
---"""
# Lo mismo que el DFS recursivo, con la pila a la vista: se saca un nodo y se meten sus vecinos.
n, m = map(int, input().split())
adj = {u: [] for u in range(1, n + 1)}
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)

pila = [1]
visto = [False] * (n + 1)
orden = []
while pila:
    u = pila.pop()
    if visto[u]:
        continue
    visto[u] = True
    orden.append(u)
    for v in sorted(adj[u], reverse=True):      # al revés, para sacar antes el más pequeño
        if not visto[v]:
            pila.append(v)
print(*orden)
