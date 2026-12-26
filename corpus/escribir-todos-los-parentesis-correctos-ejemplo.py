"""---
titulo: Escribir todos los paréntesis correctos
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  s: lista  # 1d crece list mengua no_enteros
  todos: lista  # crece list textos
entrada: |
  6
salida: |
  5
  ((()))
  (()())
  (())()
  ()(())
  ()()()
---"""
# Vuelta atrás: se abre si aún quedan por abrir y se cierra si hay alguno abierto.
def escribe(abiertos, faltan):              # faltan: huecos por rellenar
    if faltan == 0:
        todos.append("".join(s))
        return
    if abiertos < faltan:
        s.append("(")
        escribe(abiertos + 1, faltan - 1)
        s.pop()
    if abiertos > 0:
        s.append(")")
        escribe(abiertos - 1, faltan - 1)
        s.pop()


n = int(input())
todos, s = [], []
escribe(0, n)
print(len(todos))
for t in todos:
    print(t)
