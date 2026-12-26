"""---
titulo: Recorrer un árbol binario guardado en dos arrays
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  orden: lista  # 1d crece list
entrada: |
  7
  2 3
  4 5
  0 6
  0 0
  7 0
  0 0
  0 0
salida: |
  4 2 7 5 1 3 6
---"""
# Los nodos van numerados, y dos listas dicen qué hijos tiene cada uno: no hace falta ninguna clase. Primero todo lo de la izquierda, luego el nodo y luego lo de la derecha.
def recorre(u):
    if u == 0:
        return
    recorre(izq[u])
    orden.append(u)
    recorre(der[u])


n = int(input())
izq, der = [0] * (n + 1), [0] * (n + 1)     # hijos de cada nodo; 0 si no tiene
for u in range(1, n + 1):
    izq[u], der[u] = map(int, input().split())
orden = []
recorre(1)
print(*orden)
