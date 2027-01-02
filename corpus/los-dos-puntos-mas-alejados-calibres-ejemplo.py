"""---
titulo: Los dos puntos más alejados: calibres
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  p: puntos  # 2d geometria parejas tuple_list
  env: puntos  # 2d crece da_la_vuelta geometria mengua parejas seguidos tuple_list
entrada: |
  7
  1 2
  6 1
  8 5
  4 4
  3 8
  7 7
  0 6
salida: |
  65
---"""
# Los dos más alejados son vértices de la envolvente convexa. Al pasar de un lado al siguiente, el vértice
# que le queda más lejos también avanza, y nunca vuelve atrás: dando una vuelta se prueban todas las
# parejas que pueden ser. Escribe la distancia al cuadrado.
def cruz(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def lejos(a, b):
    return (a[0] - b[0])**2 + (a[1] - b[1])**2


n = int(input())
p = sorted({tuple(map(int, input().split())) for _ in range(n)})
env = []
for vuelta in range(2):                     # por debajo y, al revés, por encima
    base = len(env)
    for q in p:
        while len(env) >= base + 2 and cruz(env[-2], env[-1], q) <= 0:
            env.pop()
        env.append(q)
    env.pop()                               # es el primero de la otra mitad
    p.reverse()
if not env:
    env.append(p[0])
h = len(env)
j = 1 % h
mejor = 0
for i in range(h):
    s = (i + 1) % h
    while cruz(env[i], env[s], env[(j + 1) % h]) > cruz(env[i], env[s], env[j]):
        j = (j + 1) % h
    mejor = max(mejor, lejos(env[i], env[j]), lejos(env[s], env[j]), lejos(env[i], env[s]))
print(mejor)
