/* ---
titulo: Pasar por todos los teletransportes: camino de Euler
problema: https://cses.fi/problemset/task/1693
original: Teleporters Path
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d fila_crece fila_mengua list recorre_fila vecinos
  sobran: lista  # 1d cuenta list
  camino: lista  # 1d crece list
entrada: |
  5 6
  1 2
  1 3
  2 4
  2 5
  3 1
  4 2
salida: |
  1 3 1 2 4 2 5
--- */
// Lo mismo, con flechas y de 1 a n: de 1 sale una más de las que entran, en n entra una más, y en los demás son iguales.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> adj;
vector<int> sobran, camino;                 // sobran: las que salen menos las que entran

void dfs(int u) {
    while (!adj[u].empty()) {
        int v = adj[u].back();
        adj[u].pop_back();
        dfs(v);
    }
    camino.push_back(u);
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    sobran.resize(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        sobran[a]++;
        sobran[b]--;
    }
    bool puede = true;
    for (int u = 1; u <= n; u++)
        if (sobran[u] != (u == 1) - (u == n)) puede = false;
    if (puede) dfs(1);
    if ((int)camino.size() != m + 1) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    for (int i = m; i >= 0; i--) cout << camino[i] << " ";
    cout << "\n";
}
