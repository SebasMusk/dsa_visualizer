"""---
titulo: Mínimo de cada ventana: cola monótona
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  dq: cola  # 1d crece deque mengua
  mins: lista  # 1d crece list
entrada: |
  8 3
  2 4 3 5 8 1 2 1
salida: |
  2 3 3 1 1 1
---"""
# Si detrás de un número viene otro menor o igual, el primero ya no será nunca el mínimo: se quita. En la
# cola quedan de menor a mayor, y el mínimo de la ventana es siempre el de delante.
from collections import deque

n, k = map(int, input().split())
x = list(map(int, input().split()))
dq = deque()
mins = []
for i in range(n):
    while dq and x[dq[-1]] >= x[i]:
        dq.pop()
    dq.append(i)
    if dq[0] <= i - k:
        dq.popleft()
    if i >= k - 1:
        mins.append(x[dq[0]])
print(*mins)
