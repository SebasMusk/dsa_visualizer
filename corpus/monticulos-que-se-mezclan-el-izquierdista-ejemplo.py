"""---
titulo: Montículos que se mezclan: el izquierdista
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  cima: lista  # 1d identidad list
  x: lista  # 1d list no_enteros
entrada: |
  6 8
  7 3 9 4 1 6
  J 1 2
  J 3 4
  J 5 6
  J 1 3
  S 1
  J 1 5
  S 1
  S 5
salida: |
  3
  1
  -1
---"""
# Mezclar dos montículos normales obliga a pasar los elementos de uno en uno. En este se baja siempre por
# la derecha, y se cuida de que por ahí el camino sea corto: si el hijo derecho es más hondo que el
# izquierdo, se cambian de lado. «J a b» junta el montículo b con el a; «S a» saca el menor del a, o dice
# -1 si está vacío.
def mezcla(a, b):
    if a == 0 or b == 0:
        return a + b
    if valor[b] < valor[a]:
        a, b = b, a
    der[a] = mezcla(der[a], b)
    if corto[izq[a]] < corto[der[a]]:
        izq[a], der[a] = der[a], izq[a]
    corto[a] = corto[der[a]] + 1
    return a


n, q = map(int, input().split())
valor = [0] + list(map(int, input().split()))
izq, der = [0] * (n + 1), [0] * (n + 1)
corto = [0] + [1] * n                       # cuántos pasos a la derecha hay hasta salirse
cima = list(range(n + 1))
for _ in range(q):
    que, *x = input().split()
    a = int(x[0])
    if que == "J":
        b = int(x[1])
        cima[a] = mezcla(cima[a], cima[b])
        cima[b] = 0
    elif cima[a] == 0:
        print(-1)
    else:
        t = cima[a]
        print(valor[t])
        cima[a] = mezcla(izq[t], der[t])
