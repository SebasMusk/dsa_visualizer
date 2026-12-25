/* ---
titulo: Los k viajes más baratos
problema: https://cses.fi/problemset/task/1196
original: Flight Routes
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  veces: lista  # 1d cuenta list
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  4 6 3
  1 2 1
  1 3 3
  2 3 2
  2 4 6
  3 2 8
  3 4 1
salida: |
  4 4 7
--- */
// Dijkstra, pero dejando entrar k veces en cada ciudad: la primera vez que se sale de ella es por el camino más barato; la
// segunda, por el segundo… A la k + 1 ya no hace falta seguir.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<vector<pair<int, long long>>> g(n + 1);
    while (m--) {
        int a, b, c;
        cin >> a >> b >> c;
        g[a].push_back({b, c});
    }
    vector<int> veces(n + 1);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (++veces[u] > k) continue;
        if (u == n) cout << d << " ";
        for (auto [v, w] : g[u]) pq.push({d + w, v});
    }
    cout << "\n";
}
