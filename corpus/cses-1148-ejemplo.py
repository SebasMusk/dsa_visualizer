"""---
titulo: Cuántos sitios hay para un edificio de cada tamaño
problema: https://cses.fi/problemset/task/1148
original: Maximum Building II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # fija list por_filas textos
  sitios: rejilla  # 2d cuenta dos_indices list seguidos
  alto: lista  # 1d list
  fila: texto  # str texto
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  3 4
  ..*.
  ....
  .*..
salida: |
  10 5 2 1
  6 2 0 0
  2 0 0 0
---"""
# Fila a fila, una pila da los huecos que no se pueden ensanchar: uno de w columnas que vale para las
# alturas de menor + 1 a h. Se apunta al principio y al final de esas alturas, y las sumas acumuladas
# hacen lo demás: en un hueco de w columnas, un edificio de ancho a cabe en w - a + 1 sitios.
n, m = map(int, input().split())
g = [input() for _ in range(n)]
sitios = [[0] * (m + 2) for _ in range(n + 2)]
alto = [0] * (m + 2)                        # con un cero en cada punta
for fila in g:
    for j in range(1, m + 1):
        alto[j] = alto[j] + 1 if fila[j - 1] == "." else 0
    pila = [0]
    for j in range(1, m + 2):
        while alto[pila[-1]] > alto[j]:
            h = alto[pila.pop()]
            ancho = j - pila[-1] - 1
            menor = max(alto[pila[-1]], alto[j])
            sitios[h][ancho] += 1
            sitios[menor][ancho] -= 1
        pila.append(j)
for h in range(n, 0, -1):                   # lo que vale para una altura, vale para las menores
    for a in range(1, m + 1):
        sitios[h][a] += sitios[h + 1][a]
for h in range(1, n + 1):
    for vez in range(2):
        for a in range(m, 0, -1):
            sitios[h][a] += sitios[h][a + 1]
for h in range(1, n + 1):
    print(*sitios[h][1:m + 1])
