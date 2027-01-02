/* ---
titulo: Un vale de medio precio: Dijkstra con estado
problema: https://cses.fi/problemset/task/1195
original: Flight Discount
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: rejilla  # 2d dos_indices list
  pq: prioridad  # 2d heap mengua
entrada: |
  4 5
  1 2 6
  2 3 2
  1 3 10
  3 4 4
  2 4 14
salida: |
  9
--- */
// Cada ciudad cuenta por dos: con el vale todavía (0) o ya gastado (1). Es Dijkstra en ese grafo doble.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);
    while (m--) {
        int a, b, c;
        cin >> a >> b >> c;
        adj[a].push_back({b, c});
    }
    const long long INF = 1e18;
    vector<array<long long, 2>> dist(n + 1, {INF, INF});
    priority_queue<tuple<long long, int, int>, vector<tuple<long long, int, int>>, greater<>> pq;
    dist[1][0] = 0;
    pq.push({0, 1, 0});
    while (!pq.empty()) {
        auto [d, u, gastado] = pq.top();
        pq.pop();
        if (d > dist[u][gastado]) continue;
        for (auto [v, c] : adj[u]) {
            if (d + c < dist[v][gastado]) {
                dist[v][gastado] = d + c;
                pq.push({d + c, v, gastado});
            }
            if (!gastado && d + c / 2 < dist[v][1]) {
                dist[v][1] = d + c / 2;
                pq.push({d + c / 2, v, 1});
            }
        }
    }
    cout << dist[n][1] << "\n";
}
