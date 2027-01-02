/* ---
titulo: Árbol de expansión mínimo con Prim
problema: https://cses.fi/problemset/task/1675
original: Road Reparation
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dentro: lista  # 1d list no_enteros
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  5 6
  1 2 3
  2 3 5
  2 4 2
  3 4 8
  5 1 7
  5 4 4
salida: |
  14
--- */
// El árbol crece desde el nodo 1: cada vez entra la arista más barata que sale de él.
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
        adj[b].push_back({a, c});
    }
    vector<bool> dentro(n + 1);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
    pq.push({0, 1});
    long long total = 0;
    int cuantos = 0;
    while (!pq.empty()) {
        auto [c, u] = pq.top();
        pq.pop();
        if (dentro[u]) continue;
        dentro[u] = true;
        total += c;
        cuantos++;
        for (auto [v, w] : adj[u])
            if (!dentro[v]) pq.push({w, v});
    }
    if (cuantos == n) cout << total << "\n";
    else cout << "IMPOSSIBLE\n";
}
