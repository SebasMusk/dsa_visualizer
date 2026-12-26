/* ---
titulo: Dijkstra, y por dónde se va
problema: https://codeforces.com/problemset/problem/20/C
original: Dijkstra?
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  padre: lista  # 1d list salta
  pq: prioridad  # 2d heap mengua parejas
  camino: lista  # 1d crece list revuelve
entrada: |
  6 8
  1 2 4
  1 3 1
  3 2 2
  2 4 5
  3 4 9
  4 5 1
  3 5 10
  5 6 3
salida: |
  1 3 2 4 5 6
--- */
// Además de la distancia se apunta desde quién se llegó a cada uno. El camino sale volviendo desde el final.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);
    while (m--) {
        int a, b, w;
        cin >> a >> b >> w;
        adj[a].push_back({b, w});
        adj[b].push_back({a, w});
    }
    const long long INF = 1e18;
    vector<long long> dist(n + 1, INF);
    vector<int> padre(n + 1);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    dist[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;
        for (auto [v, w] : adj[u])
            if (d + w < dist[v]) {
                dist[v] = d + w;
                padre[v] = u;
                pq.push({dist[v], v});
            }
    }
    if (dist[n] == INF) {
        cout << -1 << "\n";
        return 0;
    }
    vector<int> camino;
    for (int u = n; u != 0; u = padre[u]) camino.push_back(u);
    reverse(camino.begin(), camino.end());
    for (int u : camino) cout << u << " ";
}
