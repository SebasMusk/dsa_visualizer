"""---
titulo: Quicksort
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: barras  # 1d entre_si intercambia list ordena_a_mano
entrada: |
  8
  5 2 9 1 6 3 8 4
salida: |
  1 2 3 4 5 6 8 9
---"""
# Se elige un pivote y se dejan los menores a su izquierda; luego, cada lado por separado.
def ordena(a, l, r):
    if l >= r:
        return
    pivote, corte = a[r], l
    for i in range(l, r):
        if a[i] < pivote:
            a[i], a[corte] = a[corte], a[i]
            corte += 1
    a[corte], a[r] = a[r], a[corte]         # el pivote, a su sitio definitivo
    ordena(a, l, corte - 1)
    ordena(a, corte + 1, r)


n = int(input())
a = list(map(int, input().split()))
ordena(a, 0, n - 1)
print(*a)
