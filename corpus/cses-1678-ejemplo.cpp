/* ---
titulo: Un ciclo en un grafo dirigido
problema: https://cses.fi/problemset/task/1678
original: Round Trip II
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  color: lista  # 1d list
  camino: lista  # 1d crece list mengua
entrada: |
  5 6
  1 2
  2 5
  1 3
  3 4
  4 5
  5 3
salida: |
  4
  5 3 4 5
--- */
// Tres colores: 0 sin ver, 1 en el camino actual, 2 acabado. Una flecha a un nodo en curso cierra un ciclo.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> adj;
vector<int> color, camino;

bool dfs(int u) {
    color[u] = 1;
    camino.push_back(u);
    for (int v : adj[u]) {
        if (color[v] == 1) {
            camino.push_back(v);
            return true;
        }
        if (color[v] == 0 && dfs(v)) return true;
    }
    color[u] = 2;
    camino.pop_back();
    return false;
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    color.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }
    for (int u = 1; u <= n; u++) {
        if (color[u] != 0 || !dfs(u)) continue;
        auto ini = find(camino.begin(), camino.end(), camino.back());       // lo de antes solo lleva hasta el ciclo
        camino.erase(camino.begin(), ini);
        cout << camino.size() << "\n";
        for (int v : camino) cout << v << " ";
        cout << "\n";
        return 0;
    }
    cout << "IMPOSSIBLE\n";
}
