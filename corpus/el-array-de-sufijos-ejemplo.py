"""---
titulo: El array de sufijos
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  sa: lista  # 1d identidad list ordena
  rango: lista  # 1d list
  clave: lista  # 2d parejas tuple_list
  nuevo: lista  # 1d list
entrada: |
  banana
salida: |
  5 3 1 0 4 2
---"""
# Se ordenan los sufijos por su primera letra, luego por las 2 primeras, las 4, las 8…
# Cada vez basta con comparar dos rangos ya calculados: el de la primera mitad y el de la segunda.
s = input()
n = len(s)
sa = list(range(n))
rango = [ord(c) for c in s]
k = 1
while True:
    clave = [(rango[i], rango[i + k] if i + k < n else -1) for i in range(n)]
    sa.sort(key=lambda i: clave[i])
    nuevo = [0] * n
    for j in range(1, n):
        nuevo[sa[j]] = nuevo[sa[j - 1]] + (clave[sa[j]] != clave[sa[j - 1]])
    rango = nuevo
    if rango[sa[-1]] == n - 1:              # ya no hay empates
        break
    k *= 2
print(*sa)
