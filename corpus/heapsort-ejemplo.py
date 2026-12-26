"""---
titulo: Heapsort
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: monticulo  # 1d entre_si hijos0 intercambia list ordena_a_mano seguidos
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
---"""
# La propia lista se convierte en un montículo: el mayor queda en a[0], y se manda al final.
def baja(i, n):
    while 2 * i + 1 < n:
        hijo = 2 * i + 1
        if hijo + 1 < n and a[hijo + 1] > a[hijo]:
            hijo += 1
        if a[i] >= a[hijo]:
            break
        a[i], a[hijo] = a[hijo], a[i]
        i = hijo


n = int(input())
a = list(map(int, input().split()))
for i in range(n // 2 - 1, -1, -1):
    baja(i, n)
for fin in range(n - 1, 0, -1):
    a[0], a[fin] = a[fin], a[0]
    baja(0, fin)
print(*a)
