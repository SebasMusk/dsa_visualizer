"""---
titulo: Paréntesis equilibrados
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  s: texto  # fija str texto
  pareja: mapa  # fija map mapa
  stack: pila  # 1d crece list mengua no_enteros solo_el_final
entrada: |
  ([]{()})[
salida: |
  NO
---"""
# Lo último que se abre es lo primero que se tiene que cerrar: eso es una pila. Al cerrar, lo de arriba tiene que ser su pareja; y al final no puede quedar nada abierto.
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
