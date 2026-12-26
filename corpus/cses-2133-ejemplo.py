"""---
titulo: Carreteras que se abren y se cierran
problema: https://cses.fi/problemset/task/2133
original: Dynamic Connectivity
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d al_padre busca_raiz identidad list raiz_igual salta
  tam: lista  # 1d cuenta list
  t: segmentos  # 2d_desigual fila_crece filas_ajenas hijos1 por_niveles recorre_fila weighted_adj
  desde: mapa  # map mapa mengua
  res: lista  # 1d list
  hechos: pila  # 1d crece list mengua solo_el_final
entrada: |
  4 2 3
  1 2
  3 4
  1 2 3
  2 1 2
  2 4 3
salida: |
  2 1 2 3
---"""
# Un DSU sabe unir y deshacer lo último, pero no quitar una arista cualquiera. Por eso se mira todo de una
# vez: cada arista vive en un tramo de tiempo, y se cuelga de los nodos de un árbol de segmentos que lo
# cubren. Al bajar por el árbol se une, y al volver se deshace.
def raiz(u):
    while padre[u] != u:
        u = padre[u]
    return u


def pon(p, l, r, a, b, e):
    if b < l or r < a:
        return
    if a <= l and r <= b:
        t[p].append(e)
        return
    c = (l + r) // 2
    pon(2 * p, l, c, a, b, e)
    pon(2 * p + 1, c + 1, r, a, b, e)


def recorre(p, l, r):
    global grupos
    hechos = []                             # los que se han colgado aquí
    for a, b in t[p]:
        a, b = raiz(a), raiz(b)
        if a == b:
            continue
        if tam[a] > tam[b]:
            a, b = b, a
        padre[a] = b
        tam[b] += tam[a]
        grupos -= 1
        hechos.append(a)
    if l == r:
        res[l] = grupos
    else:
        c = (l + r) // 2
        recorre(2 * p, l, c)
        recorre(2 * p + 1, c + 1, r)
    while hechos:                           # se deshace en orden contrario
        a = hechos.pop()
        tam[padre[a]] -= tam[a]
        padre[a] = a
        grupos += 1


n, m, k = map(int, input().split())
padre, tam = list(range(n + 1)), [1] * (n + 1)
grupos = n
t = [[] for _ in range(4 * (k + 1))]        # en cada nodo, las aristas que viven durante todo su tramo
desde = {}                                  # las abiertas, y desde cuándo
for _ in range(m):
    a, b = map(int, input().split())
    desde[min(a, b), max(a, b)] = 0
for i in range(1, k + 1):
    que, a, b = map(int, input().split())
    e = min(a, b), max(a, b)
    if que == 1:
        desde[e] = i
    else:
        pon(1, 0, k, desde.pop(e), i - 1, e)
for e, i in desde.items():
    pon(1, 0, k, i, k, e)
res = [0] * (k + 1)
recorre(1, 0, k)
print(*res)
