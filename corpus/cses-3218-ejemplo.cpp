/* ---
titulo: Cuántos saltos necesita el caballo, sin recorrer el tablero
problema: https://cses.fi/problemset/task/3218
original: Knight Moves Queries
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  5
  2 3
  2 2
  6 4
  8 8
  40 13
salida: |
  1
  4
  4
  6
  21
--- */
// Lejos de la esquina, el caballo avanza de tres en tres si las dos distancias se parecen, y si no, de dos en dos por la larga. Lo que sobra se corrige con unos pocos saltos, y hay dos
// casos que se salen de la regla: al lado, y en diagonal pegado a la esquina.
#include <bits/stdc++.h>
using namespace std;

long long saltos(long long a, long long b) {
    if (a < b) swap(a, b);
    if (a == 1 && b == 0) return 3;
    if (a == 1 && b == 1) return 4;             // no puede salirse del tablero
    if (a == 2 && b == 2) return 4;
    long long d = a - b;
    if (b > d) return d + 2 * ((b - d + 2) / 3);
    return d - 2 * ((d - b) / 4);
}

int main() {
    int n;
    cin >> n;
    while (n--) {
        long long x, y;
        cin >> x >> y;
        cout << saltos(x - 1, y - 1) << "\n";
    }
}
