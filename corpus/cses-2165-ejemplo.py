"""---
titulo: Las torres de Hanói
problema: https://cses.fi/problemset/task/2165
original: Tower of Hanoi
tema: completa
nivel: 2
autor: ejemplo
vistas:
  torres: cubetas  # 2d_desigual fila_crece fila_mengua list
  pasos: lista  # 2d crece parejas tuple_list
entrada: |
  3
salida: |
  7
  1 3
  1 2
  3 2
  1 3
  2 1
  2 3
  1 3
---"""
# Para llevar n discos a otro palo: se apartan los n - 1 de encima en el palo que sobra, se mueve el grande y se vuelven a
# poner los n - 1 sobre él. Y para mover esos n - 1 se hace lo mismo.
def lleva(n, de, a, otro):
    if n == 0:
        return
    lleva(n - 1, de, otro, a)
    torres[a].append(torres[de].pop())
    pasos.append((de + 1, a + 1))
    lleva(n - 1, otro, a, de)


n = int(input())
torres = [list(range(n, 0, -1)), [], []]
pasos = []
lleva(n, 0, 2, 1)
print(len(pasos))
for de, a in pasos:
    print(de, a)
