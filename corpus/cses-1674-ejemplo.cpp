/* ---
titulo: Subordinados: DFS en un árbol
problema: https://cses.fi/problemset/task/1674
original: Subordinates
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  hijos: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sub: lista  # 1d cuenta list
entrada: |
  7
  1 1 2 3 3 3
salida: |
  6 1 3 0 0 0 0
--- */
// Los subordinados de uno son los suyos directos, más los que tenga cada uno de ellos. Se le pregunta primero a los de abajo: por eso se suma al volver de cada llamada.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<vector<int>> hijos(n + 1);
    for (int i = 2; i <= n; i++) {
        int jefe;
        cin >> jefe;
        hijos[jefe].push_back(i);
    }
    vector<int> sub(n + 1);
    function<void(int)> dfs = [&](int u) {
        for (int v : hijos[u]) {
            dfs(v);
            sub[u] += sub[v] + 1;
        }
    };
    dfs(1);
    for (int i = 1; i <= n; i++) cout << sub[i] << " ";
    cout << "\n";
}
