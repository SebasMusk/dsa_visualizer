/* ---
titulo: Reinos: componentes fuertes con Kosaraju
problema: https://cses.fi/problemset/task/1683
original: Planets and Kingdoms
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  rev: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  orden: lista  # 1d crece list
  reino: lista  # 1d list
  vis: lista  # 1d list no_enteros
entrada: |
  6 7
  1 2
  2 3
  3 1
  3 4
  4 5
  5 4
  6 5
salida: |
  3
  2 2 2 3 3 1
--- */
// Dos DFS: el primero apunta en qué orden se acaban los nodos; el segundo, con las flechas al revés
// y empezando por el último que acabó, no se puede salir de cada componente.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> adj, rev;
vector<int> orden, reino;
vector<bool> vis;

void dfs1(int u) {
    vis[u] = true;
    for (int v : adj[u])
        if (!vis[v]) dfs1(v);
    orden.push_back(u);
}

void dfs2(int u, int k) {
    reino[u] = k;
    for (int v : rev[u])
        if (!reino[v]) dfs2(v, k);
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    rev.resize(n + 1);
    reino.resize(n + 1);
    vis.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        rev[b].push_back(a);
    }
    for (int u = 1; u <= n; u++)
        if (!vis[u]) dfs1(u);
    int k = 0;
    for (int i = n - 1; i >= 0; i--)
        if (!reino[orden[i]]) dfs2(orden[i], ++k);
    cout << k << "\n";
    for (int u = 1; u <= n; u++) cout << reino[u] << " ";
    cout << "\n";
}
