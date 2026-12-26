"""---
titulo: Buscar en un árbol de búsqueda
tema: arboles
nivel: 1
autor: ejemplo
vistas:
entrada: |
  50 30 70 20 40 60 80
  60
salida: |
  esta en 2 pasos
---"""
# A la izquierda de cada nodo van los menores y a la derecha, los mayores. Para buscar uno se compara y se elige lado: en cada paso se descarta una rama entera.
class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


def insert(root, key):
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = insert(root.left, key)
    else:
        root.right = insert(root.right, key)
    return root


root = None
for x in map(int, input().split()):
    root = insert(root, x)

busco = int(input())
cur, pasos = root, 0
while cur and cur.key != busco:
    cur = cur.left if busco < cur.key else cur.right
    pasos += 1
print("esta" if cur else "no esta", "en", pasos, "pasos")
