"""---
titulo: Un árbol de segmentos que crece cuando hace falta
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x[]: lista  # 1d list no_enteros
entrada: |
  6
  + 3
  + 10
  ? 1 8
  + 4
  + 10
  ? 4 12
salida: |
  1
  3
---"""
# Con números hasta mil millones no cabe un árbol entero. Pero solo hacen falta los nodos por los que se
# pasa: se crean al llegar a ellos, y los hijos de cada uno se guardan aparte. El 0 es «aquí no hay nada».
def nuevo():
    izq.append(0)
    der.append(0)
    cuantos.append(0)
    return len(cuantos) - 1


def pon(t, l, r, x):
    cuantos[t] += 1
    if l == r:
        return
    m = (l + r) // 2
    if x <= m:
        if izq[t] == 0:
            izq[t] = nuevo()
        pon(izq[t], l, m, x)
    else:
        if der[t] == 0:
            der[t] = nuevo()
        pon(der[t], m + 1, r, x)


def cuenta(t, l, r, a, b):                  # cuántos hay entre a y b
    if t == 0 or b < l or r < a:
        return 0
    if a <= l and r <= b:
        return cuantos[t]
    m = (l + r) // 2
    return cuenta(izq[t], l, m, a, b) + cuenta(der[t], m + 1, r, a, b)


MAX = 16                                    # en el juez, 10**9
izq, der, cuantos = [0], [0], [0]
raiz = nuevo()
for _ in range(int(input())):
    que, *x = input().split()
    if que == "+":
        pon(raiz, 1, MAX, int(x[0]))
    else:
        print(cuenta(raiz, 1, MAX, int(x[0]), int(x[1])))
