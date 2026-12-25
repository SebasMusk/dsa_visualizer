/* ---
titulo: Quién venció a cada caballero
problema: https://codeforces.com/problemset/problem/356/A
original: Knight Tournament
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  enPie: lista  # 1d crece set
  vence: lista  # 1d list
entrada: |
  7 3
  2 4 3
  1 3 1
  1 7 6
salida: |
  6 3 1 3 6 0 6
--- */
// Los que siguen en pie están en un set, en orden. En cada combate se miran solo los de ese tramo, y el que cae sale para siempre: entre todos los combates, cada uno se quita una vez.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    set<int> enPie;
    for (int i = 1; i <= n; i++) enPie.insert(i);
    vector<int> vence(n + 1);                           // 0: nadie
    while (m--) {
        int l, r, gana;
        cin >> l >> r >> gana;
        auto it = enPie.lower_bound(l);
        while (it != enPie.end() && *it <= r) {
            if (*it == gana) {
                ++it;
            } else {
                vence[*it] = gana;
                it = enPie.erase(it);
            }
        }
    }
    for (int i = 1; i <= n; i++) cout << vence[i] << " ";
    cout << "\n";
}
