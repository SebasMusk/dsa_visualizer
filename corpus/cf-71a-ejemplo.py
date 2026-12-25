"""---
titulo: Abreviar palabras largas
problema: https://codeforces.com/problemset/problem/71/A
original: Way Too Long Words
tema: cadenas
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  grafo
  conectividad
  arbol
  programacion
salida: |
  grafo
  c10d
  arbol
  p10n
---"""
# De una palabra larga quedan la primera letra, cuántas se quitan y la última: internacionalización se escribe i18n.
n = int(input())
for _ in range(n):
    palabra = input()
    if len(palabra) > 10:
        palabra = palabra[0] + str(len(palabra) - 2) + palabra[-1]
    print(palabra)
