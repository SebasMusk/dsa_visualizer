/* ---
titulo: Tres que sumen x
problema: https://cses.fi/problemset/task/1641
original: Sum of Three Values
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 2d ordena parejas tuple_list
entrada: |
  6 15
  2 7 5 1 8 4
salida: |
  1 3 5
--- */
// Se fija el primero, y los otros dos se buscan con dos punteros en la lista ordenada.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<pair<int, int>> a(n);            // valor y posición original
    for (int i = 0; i < n; i++) {
        cin >> a[i].first;
        a[i].second = i + 1;
    }
    sort(a.begin(), a.end());
    for (int i = 0; i < n; i++) {
        int l = i + 1, r = n - 1;
        while (l < r) {
            int suma = a[i].first + a[l].first + a[r].first;
            if (suma == x) {
                cout << a[i].second << " " << a[l].second << " " << a[r].second << "\n";
                return 0;
            }
            if (suma < x) l++;
            else r--;
        }
    }
    cout << "IMPOSSIBLE\n";
}
