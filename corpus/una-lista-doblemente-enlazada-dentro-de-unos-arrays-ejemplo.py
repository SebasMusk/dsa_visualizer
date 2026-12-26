"""---
titulo: Una lista doblemente enlazada dentro de unos arrays
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  valor: lista  # 1d crece list
  antes: lista  # 1d al_padre crece list
  despues: funcional  # 1d al_padre crece list salta todos_saltan
  x[]: lista  # 1d list no_enteros
entrada: |
  7
  P 0 5
  P 1 8
  P 1 7
  P 0 3
  Q 2
  P 3 9
  Q 1
salida: |
  3 7 9
---"""
# Cada nodo es una posición: valor[i], y quién tiene antes y después. El 0 hace de principio y de final a
# la vez, y así poner y quitar no tiene casos especiales. «P k x» pone x detrás del k-ésimo que se puso;
# «Q k» quita ese.
def pon(k, x):
    i = len(valor)
    valor.append(x)
    antes.append(k)
    despues.append(despues[k])
    antes[despues[k]] = i
    despues[k] = i


def quita(k):
    despues[antes[k]] = despues[k]
    antes[despues[k]] = antes[k]


valor, antes, despues = [0], [0], [0]
for _ in range(int(input())):
    que, *x = input().split()
    if que == "P":
        pon(int(x[0]), int(x[1]))
    else:
        quita(int(x[0]))
i = despues[0]
while i:
    print(valor[i], end=" ")
    i = despues[i]
print()
