/* ---
titulo: Cuántos caminos pasan por cada nodo
problema: https://cses.fi/problemset/task/1136
original: Counting Paths
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sube: rejilla  # 2d dos_indices list
  hondo: lista  # 1d list
  pasa: lista  # 1d cuenta list
entrada: |
  6 3
  1 2
  1 3
  3 4
  3 5
  5 6
  2 4
  4 6
  1 5
salida: |
  2 1 3 2 2 1
--- */
// Diferencias en un árbol: cada camino a-b suma 1 en a y en b, y resta 1 en su LCA y otro en el padre del LCA.
// Al final, lo de cada nodo es la suma de su subárbol.
#include <bits/stdc++.h>
using namespace std;

int n, q, LOG;
vector<vector<int>> adj, sube;              // sube[j][u]: el antepasado de u que está 2^j más arriba
vector<int> hondo, pasa;

void dfs(int u, int p) {
    sube[0][u] = p;
    hondo[u] = hondo[p] + 1;
    for (int j = 1; j < LOG; j++) sube[j][u] = sube[j - 1][sube[j - 1][u]];
    for (int v : adj[u])
        if (v != p) dfs(v, u);
}

int lca(int a, int b) {
    if (hondo[a] < hondo[b]) swap(a, b);
    for (int j = LOG - 1; j >= 0; j--)
        if (hondo[a] - (1 << j) >= hondo[b]) a = sube[j][a];
    if (a == b) return a;
    for (int j = LOG - 1; j >= 0; j--)
        if (sube[j][a] != sube[j][b]) a = sube[j][a], b = sube[j][b];
    return sube[0][a];
}

void acumula(int u) {
    for (int v : adj[u]) {
        if (v == sube[0][u]) continue;
        acumula(v);
        pasa[u] += pasa[v];
    }
}

int main() {
    cin >> n >> q;
    LOG = __lg(n) + 1;                      // más de n niveles no hay
    adj.resize(n + 1);
    sube.assign(LOG, vector<int>(n + 1));
    hondo.resize(n + 1);
    pasa.resize(n + 1);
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
        int c = lca(a, b);
        pasa[a]++;
        pasa[b]++;
        pasa[c]--;
        pasa[sube[0][c]]--;
    }
    acumula(1);
    for (int u = 1; u <= n; u++) cout << pasa[u] << " ";
    cout << "\n";
}
