/* ---
titulo: Cuántos caminos pasan por cada nodo
problema: https://cses.fi/problemset/task/1136
original: Counting Paths
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: lista  # 1d list salta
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

int n, q;
vector<vector<int>> adj;
vector<int> padre, hondo, pasa;

void dfs(int u, int p) {
    padre[u] = p;
    hondo[u] = hondo[p] + 1;
    for (int v : adj[u])
        if (v != p) dfs(v, u);
}

int lca(int a, int b) {                     // de uno en uno; con saltos de potencias de 2 sería más rápido
    while (a != b) {
        if (hondo[a] < hondo[b]) swap(a, b);
        a = padre[a];
    }
    return a;
}

void acumula(int u) {
    for (int v : adj[u]) {
        if (v == padre[u]) continue;
        acumula(v);
        pasa[u] += pasa[v];
    }
}

int main() {
    cin >> n >> q;
    adj.resize(n + 1);
    padre.resize(n + 1);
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
        pasa[padre[c]]--;
    }
    acumula(1);
    for (int u = 1; u <= n; u++) cout << pasa[u] << " ";
    cout << "\n";
}
