/* ---
titulo: Cuántos caminos mínimos hay
problema: https://cses.fi/problemset/task/1202
original: Investigation
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  formas: lista  # 1d list
  menos: lista  # 1d list
  mas: lista  # 1d list
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  5 6
  1 2 2
  1 3 4
  2 3 2
  3 5 1
  2 4 1
  4 5 2
salida: |
  5 3 2 3
--- */
// Dijkstra que además lleva, para cada nodo: cuántos caminos mínimos llegan, y el que menos y el que más aristas tiene.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);
    while (m--) {
        int a, b, c;
        cin >> a >> b >> c;
        adj[a].push_back({b, c});
    }
    vector<long long> dist(n + 1, 1e18);
    vector<int> formas(n + 1), menos(n + 1), mas(n + 1);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    dist[1] = 0;
    formas[1] = 1;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;
        for (auto [v, w] : adj[u]) {
            if (d + w < dist[v]) {                  // uno mejor: lo anterior ya no cuenta
                dist[v] = d + w;
                formas[v] = formas[u];
                menos[v] = menos[u] + 1;
                mas[v] = mas[u] + 1;
                pq.push({dist[v], v});
            } else if (d + w == dist[v]) {          // otro igual de bueno
                formas[v] = (formas[v] + formas[u]) % MOD;
                menos[v] = min(menos[v], menos[u] + 1);
                mas[v] = max(mas[v], mas[u] + 1);
            }
        }
    }
    cout << dist[n] << " " << formas[n] << " " << menos[n] << " " << mas[n] << "\n";
}
