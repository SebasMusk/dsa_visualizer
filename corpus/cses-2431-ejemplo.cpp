/* ---
titulo: La cifra número k de 123456789101112…
problema: https://cses.fi/problemset/task/2431
original: Digit Queries
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  numero: texto  # str texto
entrada: |
  3
  7
  19
  1234
salida: |
  7
  4
  4
--- */
// Los números de 1 cifra ocupan 9 sitios; los de 2, 90 · 2; los de 3, 900 · 3… Se van quitando grupos hasta dar con el
// de k, y dentro del grupo, una división dice en qué número cae y el resto, en cuál de sus cifras.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int q;
    cin >> q;
    while (q--) {
        long long k;
        cin >> k;
        k--;                                    // desde 0
        long long primero = 1, cifras = 1;
        while (k >= 9 * primero * cifras) {
            k -= 9 * primero * cifras;
            primero *= 10;
            cifras++;
        }
        string numero = to_string(primero + k / cifras);
        cout << numero[k % cifras] << "\n";
    }
}
