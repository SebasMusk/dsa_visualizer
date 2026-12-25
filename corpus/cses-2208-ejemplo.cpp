/* ---
titulo: Quitar una moneda de cada montón que se quiera
problema: https://cses.fi/problemset/task/2208
original: Another Game
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  2
  3
  2 5 4
  2
  6 2
salida: |
  first
  second
--- */
// Si todos los montones son pares, se haga lo que se haga queda alguno impar, y el otro lo arregla quitando una de cada impar. Así
// que gana el primero si hay alguno impar: puede dejarlos todos pares.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n;
        cin >> n;
        bool impar = false;
        for (int i = 0; i < n; i++) {
            int x;
            cin >> x;
            if (x % 2) impar = true;
        }
        cout << (impar ? "first" : "second") << "\n";
    }
}
