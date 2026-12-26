/* ---
titulo: Un torneo en el que cada uno juega lo que quiere
problema: https://cses.fi/problemset/task/1697
original: Chess Tournament
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  cola: prioridad  # 2d heap mengua parejas
  partidas: lista  # 2d crece parejas tuple_list
  rivales: lista  # 2d crece parejas tuple_list
entrada: |
  5
  3 2 2 1 2
salida: |
  5
  1 5
  1 3
  1 2
  5 4
  3 2
--- */
// Havel y Hakimi: el que más partidas quiere, contra los que más quieren de los demás. Si hay alguna
// solución, también la hay así.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    priority_queue<pair<int, int>> cola;        // {cuántas quiere, quién}
    for (int i = 1; i <= n; i++) {
        int x;
        cin >> x;
        if (x > 0) cola.push({x, i});
    }
    vector<pair<int, int>> partidas;
    while (!cola.empty()) {
        auto [v, a] = cola.top();
        cola.pop();
        if ((int)cola.size() < v) {             // no quedan rivales para todas
            cout << "IMPOSSIBLE\n";
            return 0;
        }
        vector<pair<int, int>> rivales;
        for (int k = 0; k < v; k++) {
            rivales.push_back(cola.top());
            cola.pop();
        }
        for (auto [w, b] : rivales) {
            partidas.push_back({a, b});
            if (w > 1) cola.push({w - 1, b});
        }
    }
    cout << partidas.size() << "\n";
    for (auto [a, b] : partidas) cout << a << " " << b << "\n";
}
