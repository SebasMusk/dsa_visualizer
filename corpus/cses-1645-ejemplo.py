"""---
titulo: Menor más cercano: pila monótona
problema: https://cses.fi/problemset/task/1645
original: Nearest Smaller Values
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  a: barras  # 1d fija list
  res: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  8
  2 5 1 4 8 3 2 5
salida: |
  0 1 0 3 4 3 3 7
---"""
# Si delante de un número hay otro mayor o igual, ese ya no sirve a nadie más: se quita. En la pila quedan
# solo los que aún pueden ser respuesta, y arriba, el más cercano.
n = int(input())
a = [0] + list(map(int, input().split()))
res = [0] * (n + 1)
pila = []
for i in range(1, n + 1):
    while pila and a[pila[-1]] >= a[i]:
        pila.pop()
    if pila:
        res[i] = pila[-1]
    pila.append(i)
print(*res[1:])
