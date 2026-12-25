"""---
titulo: Todos los subconjuntos
tema: completa
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  elegidos: lista  # 1d crece list mengua
entrada: |
  3
  4 7 9
salida: |
  []
  [9]
  [7]
  [7, 9]
  [4]
  [4, 9]
  [4, 7]
  [4, 7, 9]
---"""
# Cada elemento tiene dos caminos: quedarse fuera o entrar. Con n elementos, 2^n subconjuntos.
n = int(input())
a = list(map(int, input().split()))
elegidos = []


def decide(i):
    if i == n:
        print(elegidos)
        return
    decide(i + 1)                   # sin a[i]
    elegidos.append(a[i])
    decide(i + 1)                   # con a[i]
    elegidos.pop()                  # y se deja todo como estaba


decide(0)
