/* ---
titulo: Talar árboles sin que se pisen
problema: https://codeforces.com/problemset/problem/545/C
original: Woodcutters
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  arbol: lista  # 2d parejas seguidos tuple_list
entrada: |
  6
  1 2
  4 3
  6 5
  9 2
  12 1
  17 4
salida: |
  4
--- */
// Hacia la izquierda siempre que quepa, que no le quita sitio a ninguno de los que quedan. Si no, hacia la derecha: como mucho estropea uno, y ya se ha ganado este.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<long long, long long>> arbol(n);        // {dónde está, cuánto mide}
    for (auto& [x, h] : arbol) cin >> x >> h;
    long long ocupado = -2e9;                           // hasta dónde llega lo que ya está en el suelo
    int caen = 0;
    for (int i = 0; i < n; i++) {
        auto [x, h] = arbol[i];
        if (x - h > ocupado) {
            caen++;
            ocupado = x;
        } else if (i == n - 1 || x + h < arbol[i + 1].first) {
            caen++;
            ocupado = x + h;
        } else ocupado = x;
    }
    cout << caen << "\n";
}
