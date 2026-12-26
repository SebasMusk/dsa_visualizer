/* ---
titulo: Cuántas pasadas necesita la burbuja
problema: https://cses.fi/problemset/task/3151
original: Bubble Sort Rounds I
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  orden: lista  # 2d ordena parejas tuple_list
entrada: |
  7
  5 3 8 3 6 9 4
salida: |
  4
--- */
// En cada pasada, un número retrocede como mucho un sitio: cada mayor que tenga delante lo adelanta de uno
// en uno. Hacen falta tantas como lo que tenga que retroceder el que más.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<int, int>> orden(n);        // valor y sitio del que viene; los iguales no se cruzan
    for (int i = 0; i < n; i++) {
        cin >> orden[i].first;
        orden[i].second = i;
    }
    sort(orden.begin(), orden.end());
    int pasadas = 0;
    for (int sitio = 0; sitio < n; sitio++) pasadas = max(pasadas, orden[sitio].second - sitio);
    cout << pasadas << "\n";
}
