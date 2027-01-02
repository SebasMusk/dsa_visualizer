"""---
titulo: Contar inversiones al mezclar
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  junto: lista  # 1d crece list
entrada: |
  6
  5 2 6 1 3 4
salida: |
  8
---"""
# Parejas mal colocadas. Al mezclar dos mitades ordenadas, si gana una de la derecha adelanta a todas las
# que quedan a la izquierda.
def ordena(l, r):                           # a[l:r], y cuántas inversiones tenía
    if r - l < 2:
        return 0
    m = (l + r) // 2
    inv = ordena(l, m) + ordena(m, r)
    junto = []
    i, j = l, m
    while i < m or j < r:
        if j == r or (i < m and a[i] <= a[j]):
            junto.append(a[i])
            i += 1
        else:
            junto.append(a[j])
            j += 1
            inv += m - i
    a[l:r] = junto
    return inv


n = int(input())
a = list(map(int, input().split()))
print(ordena(0, n))
