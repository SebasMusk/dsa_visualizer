"""---
titulo: Qué exponente da ese resto: pasos de niño y de gigante
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  sitio: mapa  # map mapa
entrada: |
  5 13 23
salida: |
  14
---"""
# Se busca x con aˣ ≡ b (mod m), y a no comparte factores con m. Escrito como x = i·k - j, basta con guardar los b·aʲ, que son los pasos de niño, y avanzar de aᵏ en aᵏ, los de gigante,
# hasta dar con uno guardado. Son unas 2·√m cuentas en vez de m.
a, b, m = map(int, input().split())
k = int(m ** 0.5) + 1
sitio = {}
valor = b % m
for j in range(k):
    sitio[valor] = j                            # si se repite, el último: así x sale más pequeño
    valor = valor * a % m
gigante = pow(a, k, m)
valor, x = 1, -1
for i in range(1, k + 1):
    valor = valor * gigante % m
    if valor in sitio:
        x = i * k - sitio[valor]
        break
print(x)
