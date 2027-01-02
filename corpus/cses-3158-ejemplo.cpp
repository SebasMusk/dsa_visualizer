/* ---
titulo: Billetes que valen para toda una compañía
problema: https://cses.fi/problemset/task/3158
original: Bus Companies
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  precio: lista  # 1d list
  ady: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  q: prioridad  # 2d heap mengua parejas
entrada: |
  5 3
  3 5 2
  2
  1 2
  3
  1 4 5
  3
  2 3 4
salida: |
  0 3 5 5 5
--- */
// Unir todas las ciudades de una compañía entre sí serían demasiadas aristas. Mejor un nodo por compañía: subir a él cuesta el billete, y bajar en cualquiera de sus
// ciudades es gratis.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> precio(m);
    for (int& c : precio) cin >> c;
    vector<vector<pair<int, int>>> ady(n + m + 1);      // las compañías van de n + 1 a n + m
    for (int i = 0; i < m; i++) {
        int k;
        cin >> k;
        while (k--) {
            int u;
            cin >> u;
            ady[u].push_back({n + 1 + i, precio[i]});
            ady[n + 1 + i].push_back({u, 0});
        }
    }
    vector<long long> dist(n + m + 1, 4e18);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> q;
    dist[1] = 0;
    q.push({0, 1});
    while (!q.empty()) {
        auto [d, u] = q.top();
        q.pop();
        if (d > dist[u]) continue;
        for (auto [v, c] : ady[u])
            if (d + c < dist[v]) {
                dist[v] = d + c;
                q.push({dist[v], v});
            }
    }
    for (int u = 1; u <= n; u++) cout << dist[u] << " ";
    cout << "\n";
}
