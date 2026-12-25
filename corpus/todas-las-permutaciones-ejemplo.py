"""---
titulo: Todas las permutaciones
tema: completa
nivel: 1
autor: ejemplo
vistas:
  usado: lista  # 1d list no_enteros
  actual: lista  # 1d crece list mengua
entrada: |
  3
salida: |
  1 2 3
  1 3 2
  2 1 3
  2 3 1
  3 1 2
  3 2 1
---"""
# Se va llenando una lista; en cada sitio se prueban todos los que aún no se han usado.
n = int(input())
actual = []
usado = [False] * (n + 1)


def sigue():
    if len(actual) == n:
        print(*actual)
        return
    for x in range(1, n + 1):
        if usado[x]:
            continue
        usado[x] = True
        actual.append(x)
        sigue()
        actual.pop()
        usado[x] = False


sigue()
