"""---
titulo: El rectángulo libre más grande del bosque
problema: https://cses.fi/problemset/task/1147
original: Maximum Building I
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # fija list por_filas textos
  alto: lista  # 1d list
  fila: texto  # str texto
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  4 6
  ...*..
  .*....
  ......
  *...*.
salida: |
  8
---"""
# Fila a fila, cuánto se puede subir desde cada columna sin dar con un árbol. Con esas alturas, el
# rectángulo más grande que se apoya en la fila sale con una pila.
n, m = map(int, input().split())
g = [input() for _ in range(n)]
alto = [0] * (m + 1)                        # la última, siempre a cero, vacía la pila
mejor = 0
for fila in g:
    for j in range(m):
        alto[j] = alto[j] + 1 if fila[j] == "." else 0
    pila = []
    for j in range(m + 1):
        while pila and alto[pila[-1]] >= alto[j]:
            h = alto[pila.pop()]
            izq = pila[-1] + 1 if pila else 0
            mejor = max(mejor, h * (j - izq))
        pila.append(j)
print(mejor)
