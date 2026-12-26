/* ---
titulo: La mayor distancia de Manhattan, punto a punto
problema: https://cses.fi/problemset/task/3410
original: Maximum Manhattan Distances
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  menor: lista  # 1d list no_enteros
  mayor: lista  # 1d list no_enteros
entrada: |
  4
  2 1
  0 3
  5 2
  1 -1
salida: |
  0
  4
  6
  7
--- */
// Entre dos puntos hay lo que más se separen en x + y o en x - y. Así que de todos los que han salido
// basta guardar el menor y el mayor de cada una de esas dos cuentas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> menor(2, LLONG_MAX), mayor(2, LLONG_MIN);
    while (n--) {
        long long x, y;
        cin >> x >> y;
        for (int i : {0, 1}) {
            long long v = i == 0 ? x + y : x - y;
            menor[i] = min(menor[i], v);
            mayor[i] = max(mayor[i], v);
        }
        cout << max(mayor[0] - menor[0], mayor[1] - menor[1]) << "\n";
    }
}
