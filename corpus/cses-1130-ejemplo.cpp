/* ---
titulo: Parejas en un árbol
problema: https://cses.fi/problemset/task/1130
original: Tree Matching
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  cogido: lista  # 1d list no_enteros
entrada: |
  7
  1 2
  1 3
  3 4
  3 5
  5 6
  5 7
salida: |
  3
--- */
// De las hojas hacia arriba: si un nodo y su padre están libres, se emparejan. Con las hojas nunca se pierde nada.
#include <bits/stdc++.h>
using namespace std;

int n, parejas = 0;
vector<vector<int>> adj;
vector<bool> cogido;

void dfs(int u, int padre) {
    for (int v : adj[u]) {
        if (v == padre) continue;
        dfs(v, u);
        if (!cogido[u] && !cogido[v]) {
            cogido[u] = cogido[v] = true;
            parejas++;
        }
    }
}

int main() {
    cin >> n;
    adj.resize(n + 1);
    cogido.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    dfs(1, 0);
    cout << parejas << "\n";
}
