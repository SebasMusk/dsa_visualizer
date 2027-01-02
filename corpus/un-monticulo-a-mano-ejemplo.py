"""---
titulo: Un montículo a mano
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  h: monticulo  # 1d crece entre_si hijos1 intercambia list mengua ordena_a_mano seguidos
  orden: lista  # 1d list no_enteros
entrada: |
  10
  mete 5
  mete 9
  mete 2
  mete 7
  mete 1
  saca
  mete 4
  mete 3
  saca
  saca
salida: |
  1
  2
  3
---"""
# Árbol guardado en una lista: los hijos de i están en 2i y 2i + 1, y ningún hijo es menor que su padre.
def mete(x):
    h.append(x)
    i = len(h) - 1
    while i > 1 and h[i] < h[i // 2]:       # sube mientras sea menor que su padre
        h[i], h[i // 2] = h[i // 2], h[i]
        i //= 2


def saca():
    menor = h[1]
    h[1] = h[-1]
    h.pop()
    n, i = len(h) - 1, 1
    while 2 * i <= n:                       # baja cambiándose por su hijo menor
        hijo = 2 * i
        if hijo < n and h[hijo + 1] < h[hijo]:
            hijo += 1
        if h[i] <= h[hijo]:
            break
        h[i], h[hijo] = h[hijo], h[i]
        i = hijo
    return menor


h = [0]                                     # h[0] no se usa
for _ in range(int(input())):
    orden = input().split()
    if orden[0] == "mete":
        mete(int(orden[1]))
    elif len(h) == 1:
        print("vacío")
    else:
        print(saca())
