"""---
titulo: La tortuga y la liebre
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  sig: funcional  # 1d fija leida list salta todos_saltan
entrada: |
  9 1
  2 3 4 5 6 7 4 9 8
salida: |
  4 4
---"""
# Encuentra un ciclo sin guardar nada: la liebre va el doble de rápido y acaba alcanzando a la tortuga dentro del ciclo.
n, s = map(int, input().split())
sig = [0] + list(map(int, input().split()))
tortuga, liebre = sig[s], sig[sig[s]]
while tortuga != liebre:
    tortuga = sig[tortuga]
    liebre = sig[sig[liebre]]

tortuga = s                     # una vuelve a la salida; las dos, al mismo paso, se juntan donde empieza el ciclo
while tortuga != liebre:
    tortuga = sig[tortuga]
    liebre = sig[liebre]
largo = 1
liebre = sig[tortuga]
while liebre != tortuga:
    liebre = sig[liebre]
    largo += 1
print(tortuga, largo)
