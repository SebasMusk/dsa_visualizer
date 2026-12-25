"""---
titulo: Calculadora en notación polaca inversa
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  pila: pila  # 1d crece list mengua
entrada: |
  5 1 2 + 4 * + 3 -
salida: |
  14
---"""
# Los números se apilan. Un signo saca los dos de arriba y apila el resultado.
pila = []
for ficha in input().split():
    if ficha in "+-*":
        b = pila.pop()
        a = pila.pop()
        if ficha == "+":
            pila.append(a + b)
        elif ficha == "-":
            pila.append(a - b)
        else:
            pila.append(a * b)
    else:
        pila.append(int(ficha))
print(pila[0])
