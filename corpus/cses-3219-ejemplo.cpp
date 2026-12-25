/* ---
titulo: Ventana que se desliza: el menor que falta
problema: https://cses.fi/problemset/task/3219
original: Sliding Window Mex
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d list
  veces: lista  # 1d cuenta list
  faltan: lista  # 1d crece set
entrada: |
  7 4
  2 0 1 0 3 1 9
salida: |
  3 2 2 2
--- */
// El que falta nunca pasa de k, así que basta con los números de 0 a n. En un set están los que no hay en la ventana, y el menor es el primero.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> v(n), veces(n + 1);
    set<int> faltan;
    for (int i = 0; i <= n; i++) faltan.insert(i);
    for (int i = 0; i < n; i++) {
        cin >> v[i];
        if (v[i] <= n && veces[v[i]]++ == 0) faltan.erase(v[i]);
        if (i >= k) {
            int sale = v[i - k];
            if (sale <= n && --veces[sale] == 0) faltan.insert(sale);
        }
        if (i >= k - 1) cout << *faltan.begin() << " ";
    }
    cout << "\n";
}
