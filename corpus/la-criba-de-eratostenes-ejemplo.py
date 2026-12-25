"""---
titulo: La criba de Eratóstenes
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  es_primo: lista  # 1d list no_enteros
entrada: |
  30
salida: |
  2 3 5 7 11 13 17 19 23 29
---"""
# De cada primo se tachan sus múltiplos. Se empieza en p·p: los menores ya los ha tachado un primo más pequeño.
n = int(input())
es_primo = [True] * (n + 1)
es_primo[0] = es_primo[1] = False
p = 2
while p * p <= n:
    if es_primo[p]:
        for m in range(p * p, n + 1, p):
            es_primo[m] = False
    p += 1
print(*[x for x in range(n + 1) if es_primo[x]])
