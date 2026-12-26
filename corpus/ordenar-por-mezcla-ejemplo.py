"""---
titulo: Ordenar por mezcla
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  aux: lista  # 1d crece list
entrada: |
  8
  5 2 9 1 7 3 8 4
salida: |
  1 2 3 4 5 7 8 9
---"""
# Se parte en dos, se ordena cada mitad (de la misma manera) y se mezclan: siempre sale el menor de los
# dos primeros. Como solo se parte log n veces, cuesta n · log n.
def ordena(v, l, r):
    if r - l <= 1:
        return
    m = (l + r) // 2
    ordena(v, l, m)
    ordena(v, m, r)
    aux = []
    i, j = l, m
    while i < m or j < r:
        if j == r or (i < m and v[i] <= v[j]):
            aux.append(v[i])
            i += 1
        else:
            aux.append(v[j])
            j += 1
    for k in range(l, r):
        v[k] = aux[k - l]


n = int(input())
a = list(map(int, input().split()))
ordena(a, 0, n)
print(*a)
