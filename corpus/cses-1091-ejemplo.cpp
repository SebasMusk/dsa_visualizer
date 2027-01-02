/* ---
titulo: Entradas para un concierto
problema: https://cses.fi/problemset/task/1091
original: Concert Tickets
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  entradas: lista  # 1d crece set
entrada: |
  5 4
  5 3 7 8 5
  4 8 3 6
salida: |
  3
  8
  -1
  5
--- */
// Cada cliente se lleva la entrada más cara que puede pagar. El multiset las tiene siempre en orden.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    multiset<int> entradas;
    for (int i = 0; i < n; i++) {
        int precio;
        cin >> precio;
        entradas.insert(precio);
    }
    for (int i = 0; i < m; i++) {
        int maximo;
        cin >> maximo;
        auto it = entradas.upper_bound(maximo);     // la primera que ya no puede pagar
        if (it == entradas.begin()) {
            cout << -1 << "\n";
            continue;
        }
        --it;
        cout << *it << "\n";
        entradas.erase(it);
    }
}
