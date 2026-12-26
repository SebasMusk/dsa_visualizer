/* ---
titulo: Orden topológico con DFS
problema: https://cses.fi/problemset/task/1679
original: Course Schedule
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  estado: lista  # 1d list
  orden: lista  # 1d crece list
entrada: |
  6 6
  5 1
  1 2
  5 3
  3 2
  2 4
  6 4
salida: |
  6 5 3 1 2 4
--- */
// Un nodo se apunta cuando ya se ha acabado con todo lo que va detrás de él: leído al revés, es el orden.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> adj;
vector<int> estado, orden;                  // estado: 0, sin ver; 1, en curso; 2, acabado

bool dfs(int u) {
    estado[u] = 1;
    for (int v : adj[u]) {
        if (estado[v] == 1) return false;   // se vuelve a algo que está en curso: hay un ciclo
        if (estado[v] == 0 && !dfs(v)) return false;
    }
    estado[u] = 2;
    orden.push_back(u);
    return true;
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    estado.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }
    for (int u = 1; u <= n; u++)
        if (estado[u] == 0 && !dfs(u)) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }
    for (int i = n - 1; i >= 0; i--) cout << orden[i] << " ";
    cout << "\n";
}
