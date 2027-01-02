"""---
titulo: Burbuja
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d entre_si intercambia list ordena_a_mano seguidos
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
---"""
# En cada vuelta el mayor sube hasta el final, cambiando parejas desordenadas.
n = int(input())
a = list(map(int, input().split()))
for fin in range(n - 1, 0, -1):
    cambia = False
    for j in range(fin):
        if a[j] > a[j + 1]:
            a[j], a[j + 1] = a[j + 1], a[j]
            cambia = True
    if not cambia:                          # ya está ordenado
        break
print(*a)
