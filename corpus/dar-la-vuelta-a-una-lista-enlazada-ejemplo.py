"""---
titulo: Dar la vuelta a una lista enlazada
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
entrada: |
  5
  3 1 4 1 5
salida: |
  5 1 4 1 3
---"""
# Se va nodo a nodo haciendo que cada uno apunte al de antes. Hay que apuntarse primero cuál era el
# siguiente (sig), porque al cambiar next se pierde.
class Node:
    def __init__(self, val):
        self.val = val
        self.next = None


def reverse(head):
    prev = None
    while head:
        sig = head.next
        head.next = prev
        prev = head
        head = sig
    return prev


n = int(input())
head = tail = None
for x in map(int, input().split()):
    nuevo = Node(x)
    if head is None:
        head = tail = nuevo
    else:
        tail.next = nuevo
        tail = nuevo
head = reverse(head)
p = head
while p:
    print(p.val, end=" ")
    p = p.next
print()
