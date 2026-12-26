/* ---
titulo: El menor y el mayor número con esas cifras
problema: https://codeforces.com/problemset/problem/489/C
original: Given Length and Sum of Digits...
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  menor: texto  # cuenta revuelve str texto
entrada: |
  4 21
salida: |
  1299 9930
--- */
// El mayor: en cada cifra, todo lo que se pueda, de izquierda a derecha. El menor es lo mismo leído del
// revés, pero no puede empezar por 0: se aparta un 1 para la primera cifra.
#include <bits/stdc++.h>
using namespace std;

string reparte(int m, int s) {
    string cifras;
    for (int i = 0; i < m; i++) {
        int c = min(9, s);
        cifras += char('0' + c);
        s -= c;
    }
    return cifras;
}

int main() {
    int m, s;
    cin >> m >> s;
    if (m == 1 && s == 0) {
        cout << "0 0\n";
    } else if (s == 0 || s > 9 * m) {
        cout << "-1 -1\n";
    } else {
        string menor = reparte(m, s - 1), mayor = reparte(m, s);
        reverse(menor.begin(), menor.end());
        menor[0]++;
        cout << menor << " " << mayor << "\n";
    }
}
