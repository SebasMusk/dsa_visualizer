"""---
titulo: La suma de la conexión más lenta de cada pareja
problema: https://cses.fi/problemset/task/3111
original: Transfer Speeds Sum
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas crece ordena tuple_list
  padre: bosque  # 1d busca_raiz comprime list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
entrada: |
  5
  1 2 4
  2 3 7
  2 4 2
  4 5 5
salida: |
  32
---"""
# Se ponen las conexiones de la más rápida a la más lenta. Al poner una se juntan dos grupos, y es la más
# lenta del camino para todas las parejas con uno en cada lado: son tantas como el producto de sus
# tamaños.
def raiz(u):
    while padre[u] != u:
        padre[u] = padre[padre[u]]
        u = padre[u]
    return u


n = int(input())
aristas = []                                # (velocidad, a, b)
for _ in range(n - 1):
    a, b, x = map(int, input().split())
    aristas.append((x, a, b))
aristas.sort(reverse=True)
padre, tam = list(range(n + 1)), [1] * (n + 1)
total = 0
for x, a, b in aristas:
    a, b = raiz(a), raiz(b)
    total += x * tam[a] * tam[b]
    if tam[a] > tam[b]:
        a, b = b, a
    padre[a] = b
    tam[b] += tam[a]
print(total)
