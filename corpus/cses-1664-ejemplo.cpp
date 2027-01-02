/* ---
titulo: Películas que caben en un rato
problema: https://cses.fi/problemset/task/1664
original: Movie Festival Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  pelis: lista  # 2d parejas tuple_list
  ratos: lista  # 2d parejas tuple_list
  salto: rejilla  # 2d dos_indices list
entrada: |
  5 3
  2 5
  6 10
  4 7
  9 10
  7 9
  5 9
  2 10
  7 10
salida: |
  1
  3
  2
--- */
// Estando libre en t, lo mejor es la película que antes acaba de las que empiezan desde t. Eso lleva a otro momento, y
// de ahí a otro: con saltos de 1, 2, 4, 8… películas, cada consulta son unos pocos saltos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q, fin = 0;
    cin >> n >> q;
    vector<pair<int, int>> pelis(n), ratos(q);
    for (auto& [a, b] : pelis) cin >> a >> b, fin = max(fin, b);
    for (auto& [a, b] : ratos) cin >> a >> b, fin = max(fin, b);
    int LOG = __lg(n) + 1;
    vector<vector<int>> salto(LOG, vector<int>(fin + 2, fin + 1));      // fin + 1: ya no hay más
    for (auto [a, b] : pelis) salto[0][a] = min(salto[0][a], b);
    for (int t = fin; t >= 0; t--) salto[0][t] = min(salto[0][t], salto[0][t + 1]);
    for (int k = 1; k < LOG; k++)
        for (int t = 0; t <= fin + 1; t++) salto[k][t] = salto[k - 1][salto[k - 1][t]];
    for (auto [a, b] : ratos) {
        int vistas = 0;
        for (int k = LOG - 1; k >= 0; k--)
            if (salto[k][a] <= b) {
                a = salto[k][a];
                vistas += 1 << k;
            }
        cout << vistas << "\n";
    }
}
