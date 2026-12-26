/* ---
titulo: De cuántas maneras se llega al final
problema: https://cses.fi/problemset/task/1681
original: Game Routes
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  memo: lista  # 1d list
entrada: |
  5 6
  1 2
  1 3
  2 4
  3 4
  4 5
  3 5
salida: |
  3
--- */
// formas(u): caminos desde u hasta n. Guardando cada respuesta, cada nodo se calcula una sola vez.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;
int n, m;
vector<vector<int>> adj;
vector<int> memo;                           // -1: aún no se sabe

int formas(int u) {
    if (memo[u] != -1) return memo[u];
    int total = 0;
    for (int v : adj[u]) total = (total + formas(v)) % MOD;
    return memo[u] = total;
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    memo.assign(n + 1, -1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }
    memo[n] = 1;
    cout << formas(1) << "\n";
}
