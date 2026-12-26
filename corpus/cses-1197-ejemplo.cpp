/* ---
titulo: Un ciclo negativo
problema: https://cses.fi/problemset/task/1197
original: Cycle Finding
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas list
  dist: lista  # 1d list
  padre: funcional  # 1d list salta todos_saltan
  ciclo: lista  # 1d crece list revuelve
entrada: |
  4 5
  1 2 1
  2 4 1
  3 1 1
  4 1 -3
  4 3 -2
salida: |
  YES
  4 1 2 4
--- */
// Bellman-Ford empezando con todo a 0. Si la vuelta n mejora algo, subiendo n veces por los padres se cae en el ciclo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<array<int, 3>> aristas(m);
    for (auto& [a, b, w] : aristas) cin >> a >> b >> w;
    vector<long long> dist(n + 1);
    vector<int> padre(n + 1);
    int x = 0;
    for (int vuelta = 0; vuelta < n; vuelta++) {
        x = 0;
        for (auto [a, b, w] : aristas) {
            if (dist[a] + w < dist[b]) {
                dist[b] = dist[a] + w;
                padre[b] = a;
                x = b;
            }
        }
    }
    if (x == 0) {
        cout << "NO\n";
        return 0;
    }
    for (int i = 0; i < n; i++) x = padre[x];
    vector<int> ciclo = {x};
    for (int v = padre[x]; v != x; v = padre[v]) ciclo.push_back(v);
    ciclo.push_back(x);
    reverse(ciclo.begin(), ciclo.end());
    cout << "YES\n";
    for (int v : ciclo) cout << v << " ";
    cout << "\n";
}
