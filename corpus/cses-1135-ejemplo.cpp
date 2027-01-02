/* ---
titulo: Distancia entre dos nodos
problema: https://cses.fi/problemset/task/1135
original: Distance Queries
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sube: rejilla  # 2d dos_indices list salta2 salto_binario
  hondo: lista  # 1d list
entrada: |
  7 3
  1 2
  1 3
  3 4
  3 5
  5 6
  5 7
  2 6
  4 7
  6 7
salida: |
  4
  3
  2
--- */
// dist(a, b) = hondo[a] + hondo[b] - 2 · hondo[lca]. El LCA, subiendo de potencia de 2 en potencia de 2.
#include <bits/stdc++.h>
using namespace std;

int n, q, LOG;
vector<vector<int>> adj;
vector<vector<int>> sube;                   // sube[u][j]: el antepasado 2^j más arriba
vector<int> hondo;

void dfs(int u, int p) {
    sube[u][0] = p;
    for (int j = 1; j < LOG; j++) sube[u][j] = sube[sube[u][j - 1]][j - 1];
    for (int v : adj[u]) {
        if (v == p) continue;
        hondo[v] = hondo[u] + 1;
        dfs(v, u);
    }
}

int lca(int a, int b) {
    if (hondo[a] < hondo[b]) swap(a, b);
    for (int j = LOG - 1; j >= 0; j--)
        if (hondo[a] - (1 << j) >= hondo[b]) a = sube[a][j];
    if (a == b) return a;
    for (int j = LOG - 1; j >= 0; j--)
        if (sube[a][j] != sube[b][j]) a = sube[a][j], b = sube[b][j];
    return sube[a][0];
}

int main() {
    cin >> n >> q;
    LOG = __lg(n) + 1;                      // más de n niveles no hay
    adj.resize(n + 1);
    sube.assign(n + 1, vector<int>(LOG));
    hondo.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    dfs(1, 0);
    while (q--) {
        int a, b;
        cin >> a >> b;
        cout << hondo[a] + hondo[b] - 2 * hondo[lca(a, b)] << "\n";
    }
}
