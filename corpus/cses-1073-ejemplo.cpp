/* ---
titulo: Torres de cubos
problema: https://cses.fi/problemset/task/1073
original: Towers
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  cimas: lista  # 1d crece set
entrada: |
  8
  3 8 2 1 5 4 6 2
salida: |
  3
--- */
// Cada cubo va sobre el más pequeño que sea mayor que él: así se gasta la torre que menos sirve.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    multiset<int> cimas;                    // el cubo de arriba de cada torre
    for (int i = 0; i < n; i++) {
        int cubo;
        cin >> cubo;
        auto it = cimas.upper_bound(cubo);
        if (it != cimas.end()) cimas.erase(it);
        cimas.insert(cubo);
    }
    cout << cimas.size() << "\n";
}
