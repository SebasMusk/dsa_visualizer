/* ---
titulo: Quitar cifras hasta llegar a cero
problema: https://cses.fi/problemset/task/1637
original: Removing Digits
tema: dp
nivel: 1
autor: ejemplo
vistas:
  pasos: lista  # 1d list
entrada: |
  27
salida: |
  5
--- */
// Desde x se puede bajar a x menos cualquiera de sus cifras.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> pasos(n + 1);
    for (int x = 1; x <= n; x++) {
        int mejor = x;
        for (int resto = x; resto > 0; resto /= 10) {
            int c = resto % 10;                 // sus cifras, de la última a la primera
            if (c != 0) mejor = min(mejor, pasos[x - c] + 1);
        }
        pasos[x] = mejor;
    }
    cout << pasos[n] << "\n";
}
