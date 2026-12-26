"""---
titulo: El cartel más grande de la valla
problema: https://cses.fi/problemset/task/1142
original: Advertisement
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  h: barras  # 1d crece list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  8
  4 1 5 3 3 2 4 1
salida: |
  10
---"""
# Pila con alturas crecientes. Al llegar una más baja, las de arriba ya no pueden crecer: se cierra su
# rectángulo.
n = int(input())
h = list(map(int, input().split()))
h.append(0)                                 # al final, para vaciar la pila
pila = []
mejor = 0
for i in range(n + 1):
    while pila and h[pila[-1]] >= h[i]:
        alto = h[pila.pop()]
        izq = pila[-1] + 1 if pila else 0
        mejor = max(mejor, alto * (i - izq))
    pila.append(i)
print(mejor)
