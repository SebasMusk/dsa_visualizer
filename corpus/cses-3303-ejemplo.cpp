/* ---
titulo: La tienda más cercana, sin contar la de casa
problema: https://cses.fi/problemset/task/3303
original: Nearest Shops
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  llegan: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
  q: cola  # 2d deque mengua parejas
  tiendas: lista  # 1d list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
entrada: |
  6 5 2
  2 5
  1 2
  2 3
  3 4
  4 5
  1 3
salida: |
  1 3 1 1 3 -1
--- */
// Un BFS que sale de todas las tiendas a la vez, recordando de cuál viene. Cada ciudad deja pasar a las dos primeras tiendas distintas que llegan: si una es
// la suya, queda la otra.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<vector<pair<int, int>>> llegan(n + 1);       // (tienda, a qué distancia), dos como mucho
    queue<pair<int, int>> q;                    // (ciudad, tienda)
    auto llega = [&](int u, int tienda, int dist) {
        for (auto [t, d] : llegan[u]) if (t == tienda) return;
        if (llegan[u].size() == 2) return;
        llegan[u].push_back({tienda, dist});
        q.push({u, tienda});
    };
    vector<int> tiendas(k);
    for (int& t : tiendas) cin >> t;
    vector<vector<int>> ady(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    for (int t : tiendas) llega(t, t, 0);
    while (!q.empty()) {
        auto [u, tienda] = q.front();
        q.pop();
        int dist = 0;
        for (auto [t, d] : llegan[u]) if (t == tienda) dist = d;
        for (int v : ady[u]) llega(v, tienda, dist + 1);
    }
    for (int u = 1; u <= n; u++) {
        int res = -1;
        for (auto [t, d] : llegan[u]) if (t != u && res < 0) res = d;
        cout << res << " ";
    }
    cout << "\n";
}
