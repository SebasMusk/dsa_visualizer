/* ---
titulo: Ventana que se desliza: el que más sale
problema: https://cses.fi/problemset/task/3224
original: Sliding Window Mode
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d list
  veces: mapa  # cuenta map mapa
  orden: lista  # 2d crece parejas set
entrada: |
  7 4
  3 1 3 2 1 1 2
salida: |
  3 1 1 1
--- */
// Un set con las parejas (cuántas veces, número) está siempre ordenado: la moda es la primera. Cuando a un número le cambia la cuenta, se quita su
// pareja y se mete la nueva. Las veces van en negativo, para que en un empate gane el número menor.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    map<int, int> veces;
    set<pair<int, int>> orden;
    auto cambia = [&](int x, int cuanto) {
        orden.erase({-veces[x], x});
        veces[x] += cuanto;
        if (veces[x]) orden.insert({-veces[x], x});
    };
    for (int i = 0; i < n; i++) {
        cambia(v[i], 1);
        if (i >= k) cambia(v[i - k], -1);
        if (i >= k - 1) cout << orden.begin()->second << " ";
    }
    cout << "\n";
}
