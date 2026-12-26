/* ---
titulo: Colores distintos: el pequeño en el grande
problema: https://cses.fi/problemset/task/1139
original: Distinct Colors
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  colores: cubetas  # 2d_desigual entre_si fila_crece intercambia list no_nodos recorre_fila
  distintos: lista  # 1d list
entrada: |
  6
  2 3 2 2 1 3
  1 2
  1 3
  3 4
  3 5
  5 6
salida: |
  3 1 3 1 2 1
--- */
// Cada nodo junta los conjuntos de sus hijos volcando siempre el pequeño en el grande:
// cada vez que un color se mueve, su conjunto crece al menos el doble, así que se mueve pocas veces.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> adj;
vector<set<int>> colores;
vector<int> distintos;

void dfs(int u, int p) {
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs(v, u);
        if (colores[v].size() > colores[u].size()) swap(colores[u], colores[v]);
        for (int c : colores[v]) colores[u].insert(c);
        colores[v].clear();
    }
    distintos[u] = colores[u].size();
}

int main() {
    cin >> n;
    adj.resize(n + 1);
    colores.resize(n + 1);
    distintos.resize(n + 1);
    for (int u = 1; u <= n; u++) {
        int c;
        cin >> c;
        colores[u].insert(c);
    }
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    dfs(1, 0);
    for (int u = 1; u <= n; u++) cout << distintos[u] << " ";
    cout << "\n";
}
