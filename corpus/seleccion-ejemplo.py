"""---
titulo: Selección
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d entre_si intercambia list ordena_a_mano
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
---"""
# El hueco i se rellena con el menor de los que quedan.
n = int(input())
a = list(map(int, input().split()))
for i in range(n):
    menor = i
    for j in range(i + 1, n):
        if a[j] < a[menor]:
            menor = j
    a[i], a[menor] = a[menor], a[i]
print(*a)
