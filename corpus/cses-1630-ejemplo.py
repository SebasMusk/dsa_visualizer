"""---
titulo: Tareas y fechas de entrega
problema: https://cses.fi/problemset/task/1630
original: Tasks and Deadlines
tema: voraces
nivel: 1
autor: ejemplo
vistas:
  tareas: lista  # 2d crece ordena parejas tuple_list
entrada: |
  4
  6 10
  2 12
  5 9
  3 8
salida: |
  6
---"""
# Las fechas dan igual: lo que se pierde es la suma de las horas de fin, y es mínima haciendo antes las cortas.
n = int(input())
tareas = []
for _ in range(n):
    dura, entrega = map(int, input().split())
    tareas.append((dura, entrega))
tareas.sort()
hora = premio = 0
for dura, entrega in tareas:
    hora += dura
    premio += entrega - hora
print(premio)
