/* ---
titulo: Unir ciudades: componentes con DFS
problema: https://cses.fi/problemset/task/1666
original: Building Roads
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vis: lista  # 1d list no_enteros
  uno: lista  # 1d crece list
entrada: |
  7 5
  1 2
  2 3
  1 3
  4 5
  6 7
salida: |
  2
  1 4
  4 6
--- */
// Cada DFS desde un nodo sin visitar recorre un grupo entero. Para unirlos basta una carretera entre cada dos seguidos.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> adj;
vector<bool> vis;

void dfs(int u) {
    vis[u] = true;
    for (int v : adj[u])
        if (!vis[v]) dfs(v);
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    vis.resize(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    vector<int> uno;                        // un nodo de cada grupo
    for (int u = 1; u <= n; u++) {
        if (vis[u]) continue;
        uno.push_back(u);
        dfs(u);
    }
    cout << uno.size() - 1 << "\n";
    for (int i = 1; i < (int)uno.size(); i++) cout << uno[i - 1] << " " << uno[i] << "\n";
}
