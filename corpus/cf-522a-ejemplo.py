"""---
titulo: La cadena más larga de reenvíos
problema: https://codeforces.com/problemset/problem/522/A
original: Reposts
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  pasos: mapa  # map mapa
entrada: |
  5
  ana reposted Polycarp
  Luis reposted ANA
  mar reposted Polycarp
  Eva reposted luis
  Pau reposted Mar
salida: |
  4
---"""
# Quien reenvía queda un paso más lejos que aquel de quien lo recibe. Un diccionario guarda lo lejos que está cada uno.
n = int(input())
pasos = {"polycarp": 1}
for _ in range(n):
    quien, _, de = input().lower().split()      # da igual cómo se escriban las mayúsculas
    pasos[quien] = pasos[de] + 1
print(max(pasos.values()))
