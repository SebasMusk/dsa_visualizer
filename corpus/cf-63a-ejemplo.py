"""---
titulo: Quién baja antes del barco: ordenar a tu manera
problema: https://codeforces.com/problemset/problem/63/A
original: Sinking Ship
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  gente: lista  # 2d ordena tuple_list
  turno: mapa  # fija map mapa
entrada: |
  6
  Jack captain
  Alicia woman
  Carlos man
  Teddy rat
  Bob child
  Julia woman
salida: |
  Teddy
  Alicia
  Bob
  Julia
  Carlos
  Jack
---"""
# A cada cargo se le da un turno y se ordena por él. En Python, sort no cambia el orden de los que empatan.
n = int(input())
gente = [tuple(input().split()) for _ in range(n)]
turno = {"rat": 0, "woman": 1, "child": 1, "man": 2, "captain": 3}
gente.sort(key=lambda persona: turno[persona[1]])
for nombre, cargo in gente:
    print(nombre)
