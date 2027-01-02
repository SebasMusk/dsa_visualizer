"""---
titulo: Una caché LRU: lista enlazada y tabla hash
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  usados: mapa  # map mapa
  orden: lista  # 1d list no_enteros
entrada: |
  3 9
  mete 1 10
  mete 2 20
  mete 3 30
  usa 1
  mete 4 40
  usa 2
  usa 3
  mete 1 11
  usa 1
salida: |
  10
  -1
  30
  11
---"""
# Lo que se usa pasa al final; si no cabe algo nuevo, se tira lo del principio, que es lo más antiguo. Un OrderedDict hace las dos cosas sin recorrer nada: por dentro es una lista
# enlazada, y una tabla que dice en qué nodo está cada clave.
from collections import OrderedDict

caben, q = map(int, input().split())
usados = OrderedDict()
for _ in range(q):
    orden = input().split()
    clave = int(orden[1])
    if orden[0] == "usa":
        if clave not in usados:
            print(-1)
            continue
        usados.move_to_end(clave)
        print(usados[clave])
    else:
        if clave in usados:
            usados.move_to_end(clave)
        elif len(usados) == caben:
            usados.popitem(last=False)
        usados[clave] = int(orden[2])
