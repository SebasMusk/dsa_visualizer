"""---
titulo: Repartir paquetes al menor coste
problema: https://cses.fi/problemset/task/2121
original: Parcel Delivery
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas crece cuenta dos_indices list
  dist: lista  # 1d list no_enteros
  por: lista  # 1d list
  camino: lista  # 1d crece list
entrada: |
  4 5 3
  1 2 2 1
  1 3 2 5
  2 3 1 1
  2 4 1 7
  3 4 3 1
salida: |
  15
---"""
# Flujo de coste mínimo: k veces, el camino más barato con hueco. La vuelta de una arista devuelve el
# dinero, así que hay costes negativos y se busca con Bellman-Ford.
def barato():                               # Bellman-Ford: lo que cuesta llegar a cada uno, y por qué arista
    dist, por = [INF] * (n + 1), [-1] * (n + 1)
    dist[1] = 0
    for vuelta in range(n - 1):
        for i, (a, b, cap, coste) in enumerate(aristas):
            if cap > 0 and dist[a] + coste < dist[b]:
                dist[b] = dist[a] + coste
                por[b] = i
    return dist[n], por


def reparte(k):
    total = 0
    while k > 0:
        coste, por = barato()
        if coste == INF:
            return -1
        camino = []                         # las aristas, de n a 1
        v = n
        while v != 1:
            camino.append(por[v])
            v = aristas[por[v]][0]
        pasa = min(k, min(aristas[i][2] for i in camino))
        for i in camino:
            aristas[i][2] -= pasa
            aristas[i ^ 1][2] += pasa
        k -= pasa
        total += pasa * coste
    return total


INF = float("inf")
n, m, k = map(int, input().split())
aristas = []                                # la i y la i ^ 1 son la misma, de ida y de vuelta: [de, a, lo que cabe, coste]
for _ in range(m):
    a, b, c, d = map(int, input().split())
    aristas.append([a, b, c, d])
    aristas.append([b, a, 0, -d])
print(reparte(k))
