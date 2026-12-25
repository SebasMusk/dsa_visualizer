/* ---
titulo: Dos punteros: pareja que suma x
problema: https://cses.fi/problemset/task/1640
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 2d parejas tuple_list
entrada: |
  6 11
  2 7 5 1 9 4
salida: |
  1 5
--- */
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<pair<int, int>> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i].first;
        a[i].second = i + 1;
    }
    sort(a.begin(), a.end());
    int l = 0, r = n - 1;
    while (l < r) {
        int s = a[l].first + a[r].first;
        if (s == x) {
            cout << a[l].second << " " << a[r].second << "\n";
            return 0;
        }
        if (s < x) l++;
        else r--;
    }
    cout << "IMPOSSIBLE\n";
}
