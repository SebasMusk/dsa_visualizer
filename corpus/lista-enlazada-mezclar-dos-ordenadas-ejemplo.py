"""---
titulo: Lista enlazada: mezclar dos ordenadas
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  valores: lista  # 1d list
entrada: |
  1 3 5 9
  2 3 6
salida: |
  1 2 3 3 5 6 9
---"""
# De las dos listas se coge siempre el menor de los primeros y se engancha al final. No se copia nada: solo se cambian los punteros. El nodo 0 del principio es para no
# tratar aparte al primero.
class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def lista(valores):
    head = None
    for v in reversed(valores):
        head = Node(v, head)
    return head


def mezcla(a, b):
    inicio = fin = Node(0)
    while a and b:
        if a.val <= b.val:
            fin.next, a = a, a.next
        else:
            fin.next, b = b, b.next
        fin = fin.next
    fin.next = a or b
    return inicio.next


p = lista(list(map(int, input().split())))
q = lista(list(map(int, input().split())))
p = mezcla(p, q)
while p:
    print(p.val, end=" ")
    p = p.next
print()
