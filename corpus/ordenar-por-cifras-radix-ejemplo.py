"""---
titulo: Ordenar por cifras: radix
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d crece list
  cubos: cubetas  # 2d_desigual cubetas fila_crece filas_enteras list no_nodos
  cubo: lista  # 1d list
entrada: |
  8
  170 45 75 90 802 24 2 66
salida: |
  2 24 45 66 75 90 170 802
---"""
# Se reparten en diez cubos según la última cifra y se recogen en orden; luego, según la penúltima, y así.
# Recoger respeta el orden de la vuelta anterior, y por eso al final salen ordenados. No se compara nada.
n = int(input())
a = list(map(int, input().split()))
mayor = max(a)
p = 1
while p <= mayor:
    cubos = [[] for _ in range(10)]
    for x in a:
        cubos[x // p % 10].append(x)
    a = []
    for cubo in cubos:
        for x in cubo:
            a.append(x)
    p *= 10
print(*a)
