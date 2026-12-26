/* ---
titulo: La ruta con más ciudades
problema: https://cses.fi/problemset/task/1680
original: Longest Flight Route
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  grado: lista  # 1d cuenta list
  dp: lista  # 1d list
  anterior: lista  # 1d list salta
  q: cola  # 1d deque mengua
  ruta: lista  # 1d crece list revuelve
entrada: |
  6 7
  1 2
  1 3
  2 4
  3 4
  4 6
  3 5
  5 4
salida: |
  5
  1 3 5 4 6
--- */
// En un grafo sin ciclos, el camino más largo es una DP en orden topológico.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    vector<int> grado(n + 1), dp(n + 1, -1), anterior(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        grado[b]++;
    }
    queue<int> q;
    for (int u = 1; u <= n; u++)
        if (grado[u] == 0) q.push(u);
    dp[1] = 1;                              // -1: no se llega desde la ciudad 1
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (dp[u] != -1 && dp[u] + 1 > dp[v]) {
                dp[v] = dp[u] + 1;
                anterior[v] = u;
            }
            if (--grado[v] == 0) q.push(v);
        }
    }
    if (dp[n] == -1) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    vector<int> ruta;
    for (int u = n; u != 0; u = anterior[u]) ruta.push_back(u);
    reverse(ruta.begin(), ruta.end());
    cout << dp[n] << "\n";
    for (int u : ruta) cout << u << " ";
    cout << "\n";
}
