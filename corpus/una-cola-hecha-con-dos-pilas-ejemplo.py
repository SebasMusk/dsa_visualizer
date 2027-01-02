"""---
titulo: Una cola hecha con dos pilas
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  orden: lista  # 1d list no_enteros
  entrada: pila  # 1d crece list mengua solo_el_final
  salida: pila  # 1d crece list mengua solo_el_final
entrada: |
  8
  mete 4
  mete 7
  mete 1
  saca
  mete 9
  saca
  saca
  saca
salida: |
  4
  7
  1
  9
---"""
# Se mete en una pila y se saca de la otra. Al volcarla, el orden se da la vuelta.
entrada, salida = [], []

for _ in range(int(input())):
    orden = input().split()
    if orden[0] == "mete":
        entrada.append(int(orden[1]))
    else:
        if not salida:
            while entrada:
                salida.append(entrada.pop())
        print(salida.pop() if salida else "vacía")
