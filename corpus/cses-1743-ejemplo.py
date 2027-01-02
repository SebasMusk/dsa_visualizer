"""---
titulo: Reordenar sin dos letras iguales seguidas
problema: https://cses.fi/problemset/task/1743
original: String Reorder
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  veces: lista  # 1d cuenta list
  res: lista  # 1d crece list no_enteros
entrada: |
  HAPPA
salida: |
  AHPAP
---"""
# Se pone siempre la letra más pequeña posible. Solo hay que vigilar una cosa: si alguna letra ocupa ya
# más de la mitad de lo que queda, tiene que ir ella, porque si no al final sobrarían dos juntas.
def siguiente():
    for k in range(26):
        if 2 * veces[k] > quedan:           # esta no puede esperar
            return k
    for k in range(26):
        if veces[k] and k != antes:
            return k


s = input()
quedan = len(s)
veces = [0] * 26
for c in s:
    veces[ord(c) - ord("A")] += 1
if max(veces) > (quedan + 1) // 2:
    print(-1)
else:
    res = []
    antes = -1
    while quedan:
        va = siguiente()
        res.append(chr(ord("A") + va))
        veces[va] -= 1
        quedan -= 1
        antes = va
    print("".join(res))
