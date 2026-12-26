"""---
titulo: La plaza libre más apartada: un árbol k-d
problema: https://cses.fi/problemset/task/3306
original: Nearest Campsites I
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  ocupadas: lista  # 2d ordena parejas tuple_list
  p: lista  # 2d ordena parejas tuple_list
entrada: |
  6 2
  2 3
  5 4
  9 6
  4 7
  8 1
  7 2
  6 6
  1 1
salida: |
  3
---"""
# Un árbol k-d parte los puntos por la mitad, una vez por la x y otra por la y. Para buscar el más cercano
# se baja primero por el lado del que pregunta, y en el otro solo se entra si su rectángulo queda más
# cerca que el mejor hasta ahora.
class Nodo:
    def __init__(self, punto, suyos):
        self.x, self.y = punto
        self.x1 = min(x for x, y in suyos)  # el rectángulo que ocupan los suyos
        self.x2 = max(x for x, y in suyos)
        self.y1 = min(y for x, y in suyos)
        self.y2 = max(y for x, y in suyos)
        self.izq = self.der = None


def monta(p, eje):
    if not p:
        return None
    p.sort(key=lambda q: q[eje])
    m = len(p) // 2
    u = Nodo(p[m], p)
    u.izq = monta(p[:m], 1 - eje)
    u.der = monta(p[m + 1:], 1 - eje)
    return u


def al_rectangulo(u, x, y):
    if u is None:
        return 10**9
    return max(u.x1 - x, 0, x - u.x2) + max(u.y1 - y, 0, y - u.y2)


def busca(u, x, y, mejor):
    if al_rectangulo(u, x, y) >= mejor:
        return mejor
    mejor = min(mejor, abs(u.x - x) + abs(u.y - y))
    a, b = u.izq, u.der
    if al_rectangulo(b, x, y) < al_rectangulo(a, x, y):
        a, b = b, a
    mejor = busca(a, x, y, mejor)
    return busca(b, x, y, mejor)


n, m = map(int, input().split())
ocupadas = [tuple(map(int, input().split())) for _ in range(n)]
raiz = monta(ocupadas, 0)
res = 0
for _ in range(m):
    x, y = map(int, input().split())
    res = max(res, busca(raiz, x, y, 10**9))
print(res)
