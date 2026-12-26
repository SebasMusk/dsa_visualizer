"""---
titulo: Tramos con todas las letras las mismas veces
problema: https://cses.fi/problemset/task/2186
original: Special Substrings
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  letras: lista  # 1d fija list no_enteros
  sitio: mapa  # fija map mapa
  veces: lista  # 1d cuenta list
  vistas: mapa  # map mapa
entrada: |
  abbacab
salida: |
  2
---"""
# Se cuenta cuántas veces ha salido cada letra, y cada vez que han salido todas se quita una de cada. Si
# en dos sitios las cuentas son iguales, entre ellos todas han salido las mismas veces.
s = input()
letras = sorted(set(s))
sitio = {c: i for i, c in enumerate(letras)}
veces = [0] * len(letras)
faltan = len(letras)                        # cuántas están a cero
vistas = {tuple(veces): 1}                  # cada cuenta, en cuántos sitios
total = 0
for c in s:
    i = sitio[c]
    if veces[i] == 0:
        faltan -= 1
    veces[i] += 1
    if faltan == 0:
        veces = [v - 1 for v in veces]
        faltan = veces.count(0)
    clave = tuple(veces)
    total += vistas.get(clave, 0)
    vistas[clave] = vistas.get(clave, 0) + 1
print(total)
