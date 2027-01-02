/* ---
titulo: El giro más pequeño de una cadena
problema: https://cses.fi/problemset/task/1110
original: Minimal Rotation
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
entrada: |
  acab
salida: |
  abac
--- */
// Dos candidatos, i y j, que se comparan letra a letra. El que pierde en la letra k salta k + 1: ninguno
// de los que deja atrás puede ganar.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size(), i = 0, j = 1, k = 0;
    while (i < n && j < n && k < n) {
        char a = s[(i + k) % n], b = s[(j + k) % n];
        if (a == b) {
            k++;
            continue;
        }
        if (a > b) i += k + 1;
        else j += k + 1;
        if (i == j) j++;
        k = 0;
    }
    int ini = min(i, j);
    cout << s.substr(ini) + s.substr(0, ini) << "\n";
}
