/* ---
titulo: Por qué ciudades pasan todas las rutas más baratas
problema: https://cses.fi/problemset/task/1203
original: Visiting Cities
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  ida: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  vuelta: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  dist: lista  # 1d list no_enteros
  q: prioridad  # 2d heap mengua parejas
  desde: lista  # 1d fija list no_enteros
  hasta: lista  # 1d fija list no_enteros
  utiles: lista  # 2d crece ordena parejas seguidos tuple_list
  res: lista  # 1d crece list ordena
entrada: |
  5 6
  1 2 1
  1 3 2
  2 4 3
  3 4 2
  4 5 1
  2 5 9
salida: |
  3
  1 4 5
--- */
// Con la distancia desde 1 y hasta n se sabe qué vuelos sirven. Puestas las ciudades útiles por su distancia, una es obligatoria si está sola a esa distancia y ningún
// vuelo útil le pasa por encima, de una más cercana a una más lejana.
#include <bits/stdc++.h>
using namespace std;

const long long INF = 4e18;

vector<long long> dijkstra(const vector<vector<pair<int, int>>>& ady, int s) {
    vector<long long> dist(ady.size(), INF);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> q;
    dist[s] = 0;
    q.push({0, s});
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
    return dist;
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> ida(n + 1), vuelta(n + 1);
    while (m--) {
        int a, b, c;
        cin >> a >> b >> c;
        ida[a].push_back({b, c});
        vuelta[b].push_back({a, c});
    }
    auto desde = dijkstra(ida, 1), hasta = dijkstra(vuelta, n);
    vector<pair<long long, int>> utiles;        // (distancia, ciudad)
    for (int u = 1; u <= n; u++)
        if (desde[u] < INF && hasta[u] < INF && desde[u] + hasta[u] == desde[n]) utiles.push_back({desde[u], u});
    sort(utiles.begin(), utiles.end());
    long long lejos = 0;                        // lo más lejos que llega un vuelo útil de las ya vistas
    vector<int> res;
    for (int i = 0; i < (int)utiles.size(); i++) {
        auto [d, u] = utiles[i];
        bool sola = (i == 0 || utiles[i - 1].first < d) && (i + 1 == (int)utiles.size() || utiles[i + 1].first > d);
        if (sola && lejos <= d) res.push_back(u);
        for (auto [v, c] : ida[u])
            if (hasta[v] < INF && d + c + hasta[v] == desde[n]) lejos = max(lejos, d + c);
    }
    sort(res.begin(), res.end());
    cout << res.size() << "\n";
    for (int u : res) cout << u << " ";
    cout << "\n";
}
