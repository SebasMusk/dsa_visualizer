"""---
titulo: Recoger los números en orden, con cambios
problema: https://cses.fi/problemset/task/2217
original: Collecting Numbers II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  num: lista  # 1d entre_si intercambia list
  donde: lista  # 1d list seguidos
  parejas: lista  # 1d crece set
entrada: |
  5 3
  4 2 1 5 3
  2 3
  1 5
  2 3
salida: |
  2
  3
  4
---"""
# Hace falta otra vuelta cada vez que x+1 está antes que x. Al cambiar dos de sitio, eso solo puede haber
# cambiado para ellos y sus vecinos de valor: se quitan esas parejas de la cuenta, se cambian, y se
# vuelven a contar.
n, m = map(int, input().split())
num = [0, *map(int, input().split()), 0]
donde = [0] * (n + 2)
donde[n + 1] = n + 1
for i in range(1, n + 1):
    donde[num[i]] = i
vueltas = 1
for x in range(1, n):
    vueltas += donde[x] > donde[x + 1]
for _ in range(m):
    a, b = map(int, input().split())
    parejas = set()                         # las que empiezan en x: (x, x+1)
    for x in (num[a], num[b]):
        parejas.add(x - 1)
        parejas.add(x)
    for x in parejas:
        vueltas -= donde[x] > donde[x + 1]
    num[a], num[b] = num[b], num[a]
    donde[num[a]] = a
    donde[num[b]] = b
    for x in parejas:
        vueltas += donde[x] > donde[x + 1]
    print(vueltas)
