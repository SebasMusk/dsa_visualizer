"""---
titulo: Paréntesis equilibrados
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  s: texto  # fija str texto
  pareja: mapa  # fija map mapa
  stack: pila  # 1d crece list mengua no_enteros
entrada: |
  ([]{()})[
salida: |
  NO
---"""
s = input()
pareja = {")": "(", "]": "[", "}": "{"}
stack = []
bien = True
for ch in s:
    if ch in pareja:
        if not stack or stack.pop() != pareja[ch]:
            bien = False
            break
    else:
        stack.append(ch)
print("SI" if bien and not stack else "NO")
