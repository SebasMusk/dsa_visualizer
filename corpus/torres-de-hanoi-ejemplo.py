"""---
titulo: Torres de Hanoi
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  torre: cubetas  # 2d_desigual fila_crece fila_mengua list
entrada: |
  3
salida: |
  7
---"""
# Para mover n discos: se apartan n - 1, se mueve el grande y se ponen los n - 1 encima.
def mueve(n, de, a, aparte):
    global movimientos
    if n == 0:
        return
    mueve(n - 1, de, aparte, a)
    torre[a].append(torre[de].pop())
    movimientos += 1
    mueve(n - 1, aparte, a, de)


n = int(input())
torre = [[], [], []]
movimientos = 0
for disco in range(n, 0, -1):
    torre[0].append(disco)
mueve(n, 0, 2, 1)
print(movimientos)
