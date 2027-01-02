/* ---
titulo: Bellman-Ford
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas list
  dist: lista  # 1d list no_enteros
entrada: |
  5 7
  1 2 6
  1 3 7
  2 4 5
  3 4 -3
  2 5 -4
  4 2 -2
  3 5 9
salida: |
  0 2 7 4 -2
--- */
// Con aristas negativas no vale Dijkstra. Se repasan todas las aristas n - 1 veces: un camino mínimo no
// tiene más.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<array<int, 3>> aristas(m);
    for (auto& [a, b, w] : aristas) cin >> a >> b >> w;
    const long long INF = 1e18;
    vector<long long> dist(n + 1, INF);
    dist[1] = 0;
    for (int vuelta = 1; vuelta < n; vuelta++) {
        bool cambia = false;
        for (auto [a, b, w] : aristas)
            if (dist[a] < INF && dist[a] + w < dist[b]) {
                dist[b] = dist[a] + w;
                cambia = true;
            }
        if (!cambia) break;                 // ya no mejora nada: se puede parar antes
    }
    for (int u = 1; u <= n; u++) {
        if (dist[u] == INF) cout << "- ";
        else cout << dist[u] << " ";
    }
    cout << "\n";
}
