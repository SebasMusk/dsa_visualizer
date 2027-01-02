/* ---
titulo: Cuánto tarda la pelota en volver, y por cuántas casillas pasa
problema: https://cses.fi/problemset/task/3216
original: Bouncing Ball Cycle
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  3
  5 4
  3 3
  7 5
salida: |
  24 10
  4 3
  24 12
--- */
// Vuelve cuando la fila y la columna acaban de ir y venir a la vez: a los 2 · mcm(n - 1, m - 1) pasos. A
// la mitad llega a una esquina y desanda el camino; así que solo se repiten las casillas en las que el de
// ida se cruza consigo mismo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n, m;
        cin >> n >> m;
        long long a = n - 1, b = m - 1, mitad = a / gcd(a, b) * b;
        long long idas = mitad / a, vueltas = mitad / b;
        long long cruces = (idas - 1) * (vueltas - 1) / 2;
        cout << 2 * mitad << " " << mitad + 1 - cruces << "\n";
    }
}
