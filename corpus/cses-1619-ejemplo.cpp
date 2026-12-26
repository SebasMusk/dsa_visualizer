/* ---
titulo: Clientes a la vez en un restaurante
problema: https://cses.fi/problemset/task/1619
original: Restaurant Customers
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  sucesos: lista  # 2d crece ordena parejas tuple_list
entrada: |
  4
  5 8
  2 4
  3 9
  6 10
salida: |
  3
--- */
// Cada llegada suma 1 y cada salida resta 1. Con todo en orden, solo hay que ir sumando.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<int, int>> sucesos;
    for (int i = 0; i < n; i++) {
        int llega, sale;
        cin >> llega >> sale;
        sucesos.push_back({llega, +1});
        sucesos.push_back({sale, -1});
    }
    sort(sucesos.begin(), sucesos.end());
    int dentro = 0, mejor = 0;
    for (auto [hora, cambio] : sucesos) {
        dentro += cambio;
        mejor = max(mejor, dentro);
    }
    cout << mejor << "\n";
}
