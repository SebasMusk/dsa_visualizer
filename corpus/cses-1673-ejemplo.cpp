/* ---
titulo: La mayor puntuación: ciclos que suman sin fin
problema: https://cses.fi/problemset/task/1673
original: High Score
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas list
  llega: lista  # 1d list no_enteros
  d: lista  # 1d list no_enteros
entrada: |
  4 5
  1 2 3
  2 4 -1
  1 3 -2
  3 4 7
  1 4 4
salida: |
  5
--- */
// Bellman-Ford buscando el máximo. Si en la vuelta n algo mejora todavía, hay un ciclo que suma:
// solo importa si se llega a él desde 1 y desde él se llega a n.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<array<int, 3>> aristas(m);
    for (auto& [a, b, w] : aristas) cin >> a >> b >> w;
    vector<bool> llega(n + 1);              // desde qué nodos se llega a n
    llega[n] = true;
    for (int i = 0; i < n; i++)
        for (auto [a, b, w] : aristas)
            if (llega[b]) llega[a] = true;
    const long long INF = 1e18;
    vector<long long> d(n + 1, -INF);
    d[1] = 0;
    for (int vuelta = 1; vuelta <= n; vuelta++) {
        for (auto [a, b, w] : aristas) {
            if (d[a] == -INF || !llega[b] || d[a] + w <= d[b]) continue;
            d[b] = d[a] + w;
            if (vuelta == n) {
                cout << -1 << "\n";
                return 0;
            }
        }
    }
    cout << d[n] << "\n";
}
