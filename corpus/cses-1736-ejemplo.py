"""---
titulo: Sumar 1, 2, 3… a un tramo
problema: https://cses.fi/problemset/task/1736
original: Polynomial Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  suma: segmentos  # 1d cuenta hijos1 list
  primero: segmentos  # 1d cuenta hijos1 list
  sube: segmentos  # 1d cuenta hijos1 list
entrada: |
  5 3
  4 2 3 1 7
  1 2 5
  1 1 3
  2 2 4
salida: |
  17
---"""
# Lo pendiente de un nodo es una escalera: su primer escalón y cuánto sube cada vez. Dos escaleras se
# suman escalón a escalón, así que basta con esos dos números. Al bajar, la mitad derecha empieza unos
# escalones más arriba.
def apunta(p, l, r, pri, sub):
    k = r - l + 1
    suma[p] += k * pri + sub * k * (k - 1) // 2
    primero[p] += pri
    sube[p] += sub


def baja(p, l, r):
    m = (l + r) // 2
    apunta(2 * p, l, m, primero[p], sube[p])
    apunta(2 * p + 1, m + 1, r, primero[p] + sube[p] * (m + 1 - l), sube[p])
    primero[p] = sube[p] = 0


def construye(p, l, r):
    if l == r:
        suma[p] = x[l]
        return
    m = (l + r) // 2
    construye(2 * p, l, m)
    construye(2 * p + 1, m + 1, r)
    suma[p] = suma[2 * p] + suma[2 * p + 1]


def escalera(p, l, r, a, b):                # a la posición i, i - a + 1
    if b < l or r < a:
        return
    if a <= l and r <= b:
        apunta(p, l, r, l - a + 1, 1)
        return
    baja(p, l, r)
    m = (l + r) // 2
    escalera(2 * p, l, m, a, b)
    escalera(2 * p + 1, m + 1, r, a, b)
    suma[p] = suma[2 * p] + suma[2 * p + 1]


def pide(p, l, r, a, b):
    if b < l or r < a:
        return 0
    if a <= l and r <= b:
        return suma[p]
    baja(p, l, r)
    m = (l + r) // 2
    return pide(2 * p, l, m, a, b) + pide(2 * p + 1, m + 1, r, a, b)


n, q = map(int, input().split())
x = [0] + list(map(int, input().split()))
suma, primero, sube = [0] * (4 * n), [0] * (4 * n), [0] * (4 * n)
construye(1, 1, n)
for _ in range(q):
    que, a, b = map(int, input().split())
    if que == 1:
        escalera(1, 1, n, a, b)
    else:
        print(pide(1, 1, n, a, b))
