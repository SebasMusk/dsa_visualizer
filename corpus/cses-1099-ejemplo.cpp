/* ---
titulo: El Nim de la escalera
problema: https://cses.fi/problemset/task/1099
original: Stair Game
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  monedas: lista  # 1d list
entrada: |
  2
  5
  0 2 1 3 4
  4
  5 3 2 3
salida: |
  first
  second
--- */
// Cada jugada baja monedas un escalón. Solo cuentan los escalones impares: lo que se baja de uno par lo
// puede volver a bajar el otro, y todo queda como estaba. Es un Nim con esos montones.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, x = 0;
        cin >> n;
        vector<int> monedas(n);
        for (int& m : monedas) cin >> m;
        for (int i = 1; i < n; i += 2) x ^= monedas[i];
        cout << (x ? "first" : "second") << "\n";
    }
}
