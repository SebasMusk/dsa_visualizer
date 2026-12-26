"""---
titulo: De un planeta a otro
problema: https://cses.fi/problemset/task/1160
original: Planets Queries II
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  salto: rejilla  # 2d crece dos_indices list
  antes: lista  # 1d list
  hondo: lista  # 1d list
  puesto: lista  # 1d list
  largo: lista  # 1d list
  cuando: lista  # 1d list
  camino: lista  # 1d crece list
entrada: |
  6 4
  2 3 4 2 1 3
  1 4
  5 3
  4 3
  3 1
salida: |
  3
  3
  2
  -1
---"""
# Siguiendo los teletransportes se acaba siempre en un ciclo. A cada planeta se le pone su distancia a la
# vuelta: si b está por delante de a en la misma cola, la resta de distancias dice cuántos saltos hay; y
# se comprueba. Si b está en el ciclo, al llegar aún hay que dar parte de la vuelta.
def lleva(u, k):
    for i in range(LOG):
        if k >> i & 1:
            u = salto[i][u]
    return u


n, q = map(int, input().split())
LOG = n.bit_length()
salto = [[0] + list(map(int, input().split()))]
for k in range(1, LOG):
    antes = salto[k - 1]
    salto.append([antes[antes[u]] for u in range(n + 1)])
hondo = [-1] * (n + 1)                      # cuántos planetas distintos se visitan saliendo de cada uno
puesto, largo = [0] * (n + 1), [0] * (n + 1)       # y en los del ciclo, su sitio en él y lo que mide
cuando = [0] * (n + 1)
for s in range(1, n + 1):
    camino = []
    u = s
    while hondo[u] == -1 and cuando[u] != s:
        cuando[u] = s
        puesto[u] = len(camino)
        camino.append(u)
        u = salto[0][u]
    empieza, van = len(camino), hondo[u]
    if van == -1:                           # ciclo nuevo: todos los suyos miden lo mismo
        empieza = puesto[u]
        van = len(camino) - empieza
        for v in camino[empieza:]:
            hondo[v] = largo[v] = van
    for v in reversed(camino[:empieza]):
        van += 1
        hondo[v] = van
for _ in range(q):
    a, b = map(int, input().split())
    k, res = hondo[a] - hondo[b], -1
    if k >= 0:
        c = lleva(a, k)
        if c == b:
            res = k
        elif largo[b] and largo[c]:         # los dos, en un ciclo: ¿el mismo?
            falta = (puesto[b] - puesto[c]) % largo[b]
            if lleva(c, falta) == b:
                res = k + falta
    print(res)
