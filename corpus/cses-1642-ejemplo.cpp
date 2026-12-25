/* ---
titulo: Cuatro que suman x
problema: https://cses.fi/problemset/task/1642
original: Sum of Four Values
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  pareja: mapa  # grupos map mapa_listas
entrada: |
  8 15
  3 2 5 8 1 3 2 3
salida: |
  1 2 4 7
--- */
// Se apuntan las sumas de las parejas que quedan a la izquierda. Al llegar a una pareja (i, j), si la suma que le falta
// está apuntada, ya hay cuatro; y como solo hay parejas de antes de i, no se repite ninguno.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int& v : a) cin >> v;
    unordered_map<int, pair<int, int>> pareja;
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            auto it = pareja.find(x - a[i] - a[j]);
            if (it != pareja.end()) {
                auto [p, q] = it->second;
                cout << p + 1 << " " << q + 1 << " " << i + 1 << " " << j + 1 << "\n";
                return 0;
            }
        }
        for (int j = 0; j < i; j++) pareja[a[i] + a[j]] = {j, i};
    }
    cout << "IMPOSSIBLE\n";
}
