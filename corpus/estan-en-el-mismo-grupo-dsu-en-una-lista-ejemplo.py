"""---
titulo: ¿Están en el mismo grupo? DSU en una lista
tema: conexion
nivel: 1
autor: ejemplo
vistas:
  padre: bosque  # 1d al_padre busca_raiz comprime identidad list raiz_igual salta todos_saltan
entrada: |
  6 7
  1 1 2
  1 3 4
  2 1 4
  1 2 3
  2 1 4
  1 5 6
  2 6 1
salida: |
  no
  sí
  no
---"""
# Cada elemento apunta a otro de su grupo, y el que se apunta a sí mismo es el representante.
n, q = map(int, input().split())
padre = list(range(n + 1))

def busca(x):
    while padre[x] != x:
        padre[x] = padre[padre[x]]      # de paso, acorta el camino
        x = padre[x]
    return x

for _ in range(q):
    orden, a, b = map(int, input().split())
    if orden == 1:
        padre[busca(a)] = busca(b)
    else:
        print("sí" if busca(a) == busca(b) else "no")
