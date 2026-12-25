/* ---
titulo: Carreteras imprescindibles: puentes
problema: https://cses.fi/problemset/task/2076
original: Necessary Roads
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  puentes: lista  # 2d crece parejas tuple_list
entrada: |
  7 8
  1 2
  2 3
  3 1
  3 4
  4 5
  5 6
  6 4
  5 7
salida: |
  2
  5 7
  3 4
--- */
// low[u]: lo más arriba que se llega desde el subárbol de u con una sola arista de las que no son del árbol.
// Si desde v no se puede subir hasta u por otro sitio, la arista u-v es un puente.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj = 0;
vector<vector<int>> adj;
vector<int> num, low;
vector<pair<int, int>> puentes;

void dfs(int u, int padre) {
    num[u] = low[u] = ++reloj;
    for (int v : adj[u]) {
        if (v == padre) continue;
        if (num[v]) {
            low[u] = min(low[u], num[v]);
            continue;
        }
        dfs(v, u);
        low[u] = min(low[u], low[v]);
        if (low[v] > num[u]) puentes.push_back({u, v});
    }
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    num.resize(n + 1);
    low.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    for (int u = 1; u <= n; u++)
        if (!num[u]) dfs(u, 0);
    cout << puentes.size() << "\n";
    for (auto [a, b] : puentes) cout << a << " " << b << "\n";
}
