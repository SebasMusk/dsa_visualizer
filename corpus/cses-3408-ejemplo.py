"""---
titulo: ¿Pueden estar todas estas aristas a la vez?
problema: https://cses.fi/problemset/task/3408
original: MST Edge Set Check
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  aristas: lista  # 2d fija tuple_list
  padre: bosque  # 1d busca_raiz identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  por_peso: cubetas  # fila_crece filas_ajenas grupos map mapa_listas recorre_fila
  bien: lista  # 1d list no_enteros
  hechos: pila  # 2d crece mengua parejas solo_el_final tuple_list
entrada: |
  4 5 2
  1 2 1
  2 3 2
  1 3 2
  3 4 3
  1 4 3
  2
  2 3
  2
  1 4
salida: |
  NO
  YES
---"""
# Las de cada peso se miran por separado: con las más baratas ya puestas, las del conjunto no pueden
# cerrar un ciclo entre ellas. Se prueban uniendo, y se deshace para el conjunto siguiente.
def raiz(u):
    while padre[u] != u:
        u = padre[u]
    return u


def une(a, b):
    a, b = raiz(a), raiz(b)
    if a == b:
        return False
    if tam[a] > tam[b]:
        a, b = b, a
    padre[a] = b
    tam[b] += tam[a]
    hechos.append((a, b))
    return True


def deshaz():
    while hechos:
        u, p = hechos.pop()
        padre[u] = u
        tam[p] -= tam[u]


n, m, q = map(int, input().split())
aristas = [tuple(map(int, input().split())) for _ in range(m)]
padre, tam = list(range(n + 1)), [1] * (n + 1)
hechos = []                                 # (el colgado, su nuevo padre), para poder deshacer
por_peso = {}                               # peso → [(conjunto, a, b)]; el conjunto q son todas
for a, b, w in aristas:
    por_peso.setdefault(w, []).append((q, a, b))
for s in range(q):
    k = int(input())
    for i in map(int, input().split()):
        a, b, w = aristas[i - 1]
        por_peso[w].append((s, a, b))
bien = [True] * q
for w in sorted(por_peso):
    antes = -1
    for s, a, b in sorted(por_peso[w]):
        if s != antes:                      # empieza otro conjunto
            deshaz()
        antes = s
        if not une(a, b) and s < q:
            bien[s] = False
    hechos.clear()                          # las del último, que son todas, se quedan
for x in bien:
    print("YES" if x else "NO")
