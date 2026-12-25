/* ---
titulo: Ciudades imprescindibles: puntos de articulación
problema: https://cses.fi/problemset/task/2077
original: Necessary Cities
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  clave: lista  # 1d list no_enteros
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
  3
  3 4 5
--- */
// Como los puentes, pero de nodos: u es imprescindible si algún hijo suyo no puede subir más arriba que u.
// La raíz del DFS lo es si tiene más de un hijo.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj = 0;
vector<vector<int>> adj;
vector<int> num, low;
vector<bool> clave;

void dfs(int u, int padre) {
    num[u] = low[u] = ++reloj;
    int hijos = 0;
    for (int v : adj[u]) {
        if (v == padre) continue;
        if (num[v]) {
            low[u] = min(low[u], num[v]);
            continue;
        }
        dfs(v, u);
        hijos++;
        low[u] = min(low[u], low[v]);
        if (padre && low[v] >= num[u]) clave[u] = true;
    }
    if (!padre && hijos > 1) clave[u] = true;
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    num.resize(n + 1);
    low.resize(n + 1);
    clave.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    for (int u = 1; u <= n; u++)
        if (!num[u]) dfs(u, 0);
    cout << count(clave.begin(), clave.end(), true) << "\n";
    for (int u = 1; u <= n; u++)
        if (clave[u]) cout << u << " ";
    cout << "\n";
}
