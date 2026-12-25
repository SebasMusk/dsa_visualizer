/* ---
titulo: Dijkstra
problema: https://cses.fi/problemset/task/1671
original: Shortest Routes I
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  d: lista  # 1d list no_enteros
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  6 8
  1 2 7
  1 3 2
  3 2 3
  2 4 1
  3 4 8
  4 5 2
  3 5 9
  5 6 1
salida: |
  0 5 2 6 8 9
--- */
// Se va fijando la distancia del que está más cerca de todos los que esperan: como no hay aristas negativas, ya no puede mejorar. Desde él se mejora a sus vecinos. El
// montículo da siempre el más cercano; lo que se quedó viejo se salta.
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
typedef pair<ll, int> pli;

int main() {
    cin.tie(0)->sync_with_stdio(0);
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> g(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b, c;
        cin >> a >> b >> c;
        g[a].push_back({b, c});
    }
    vector<ll> d(n + 1, 1e18);
    priority_queue<pli, vector<pli>, greater<pli>> pq;
    d[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [w, u] = pq.top();
        pq.pop();
        if (w > d[u]) continue;
        for (auto [v, c] : g[u]) {
            if (d[u] + c < d[v]) {
                d[v] = d[u] + c;
                pq.push({d[v], v});
            }
        }
    }
    for (int i = 1; i <= n; i++) cout << d[i] << " ";
    cout << "\n";
}
