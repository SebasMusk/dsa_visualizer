/* ---
titulo: Subsecuencias sin nada repetido
problema: https://cses.fi/problemset/task/3421
original: Distinct Values Subsequences
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  veces: mapa  # cuenta map mapa
entrada: |
  5
  1 2 1 3 1
salida: |
  15
--- */
// De cada valor se puede coger una de sus apariciones, o ninguna: se multiplican las opciones. Y se quita
// la vacía.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const long long MOD = 1e9 + 7;
    int n;
    cin >> n;
    map<int, int> veces;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        veces[x]++;
    }
    long long total = 1;
    for (auto [x, cuantas] : veces) total = total * (cuantas + 1) % MOD;
    cout << (total - 1 + MOD) % MOD << "\n";
}
