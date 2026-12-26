/* ---
titulo: DFS en una matriz de adyacencia
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  g: matriz  # 2d dos_indices filas_enteras list matriz
  grupo: lista  # 1d list
entrada: |
  6
  0 1 0 0 0 1
  1 0 0 0 0 0
  0 0 0 1 1 0
  0 0 1 0 1 0
  0 0 1 1 0 0
  1 0 0 0 0 0
salida: |
  2
  1 1 2 2 2 1
--- */
// g[u][v] vale 1 si hay arista. Para ver los vecinos de u se recorre su fila entera.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> g;
vector<int> grupo;

void dfs(int u, int k) {
    grupo[u] = k;
    for (int v = 0; v < n; v++)
        if (g[u][v] && !grupo[v]) dfs(v, k);
}

int main() {
    cin >> n;
    g.assign(n, vector<int>(n));
    grupo.resize(n);
    for (auto& fila : g)
        for (int& x : fila) cin >> x;
    int k = 0;
    for (int u = 0; u < n; u++)
        if (!grupo[u]) dfs(u, ++k);
    cout << k << "\n";
    for (int x : grupo) cout << x << " ";
    cout << "\n";
}
