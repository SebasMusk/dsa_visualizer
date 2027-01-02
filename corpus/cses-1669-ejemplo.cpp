/* ---
titulo: Encontrar un ciclo
problema: https://cses.fi/problemset/task/1669
original: Round Trip
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: lista  # 1d list salta
  vis: lista  # 1d list no_enteros
  ciclo: lista  # 1d crece list
entrada: |
  6 6
  1 2
  2 3
  3 4
  4 5
  5 3
  1 6
salida: |
  4
  3 5 4 3
--- */
// En el DFS, si un vecino ya está visitado y no es por donde hemos venido, se ha cerrado un ciclo.
#include <bits/stdc++.h>
using namespace std;

int n, m, ini, fin;
vector<vector<int>> adj;
vector<int> padre;
vector<bool> vis;

bool dfs(int u) {
    vis[u] = true;
    for (int v : adj[u]) {
        if (v == padre[u]) continue;
        if (vis[v]) {
            ini = v;
            fin = u;
            return true;
        }
        padre[v] = u;
        if (dfs(v)) return true;
    }
    return false;
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    padre.resize(n + 1);
    vis.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    for (int u = 1; u <= n; u++) {
        if (vis[u] || !dfs(u)) continue;
        vector<int> ciclo = {ini};          // de fin se sube por los padres hasta ini
        for (int v = fin; v != ini; v = padre[v]) ciclo.push_back(v);
        ciclo.push_back(ini);
        cout << ciclo.size() << "\n";
        for (int v : ciclo) cout << v << " ";
        cout << "\n";
        return 0;
    }
    cout << "IMPOSSIBLE\n";
}
