/* ---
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
--- */
// Se busca x con aˣ ≡ b (mod m), y a no comparte factores con m. Escrito como x = i·k - j, basta con
// guardar los b·aʲ, que son los pasos de niño, y avanzar de aᵏ en aᵏ, los de gigante, hasta dar con uno
// guardado. Son unas 2·√m cuentas en vez de m.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long a, b, m;
    cin >> a >> b >> m;
    long long k = sqrtl(m) + 1;
    unordered_map<long long, int> sitio;
    long long valor = b % m, gigante = 1;
    for (int j = 0; j < k; j++) {
        sitio[valor] = j;                       // si se repite, el último: así x sale más pequeño
        valor = valor * a % m;
        gigante = gigante * a % m;
    }
    long long x = -1;
    valor = 1;
    for (int i = 1; i <= k; i++) {
        valor = valor * gigante % m;
        if (sitio.count(valor)) {
            x = i * k - sitio[valor];
            break;
        }
    }
    cout << x << "\n";
}
