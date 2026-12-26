/* ---
titulo: El tramo con la media más alta que acaba en cada sitio
problema: https://cses.fi/problemset/task/3301
original: Maximum Average Subarrays
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  pila: pila  # 2d crece mengua parejas solo_el_final tuple_list
entrada: |
  7
  2 5 3 6 1 4 8
salida: |
  1 1 2 1 4 1 1
--- */
// Con las sumas acumuladas, la media de un tramo es la pendiente entre dos puntos (posición, suma). El
// mejor sitio para empezar es el de la tangente a la envolvente de abajo: la pila de siempre, que quita
// los puntos que quedan por encima.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<long long, long long>> pila = {{0, 0}};
    long long suma = 0;
    for (int i = 1; i <= n; i++) {
        long long x;
        cin >> x;
        suma += x;
        while (pila.size() > 1) {
            auto [x1, y1] = pila[pila.size() - 2];
            auto [x2, y2] = pila.back();
            if ((y2 - y1) * (i - x2) < (suma - y2) * (x2 - x1)) break;
            pila.pop_back();
        }
        cout << i - pila.back().first << " ";
        pila.push_back({i, suma});
    }
    cout << "\n";
}
