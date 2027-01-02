/* ---
titulo: Restaurantes sin demasiados gatos en el camino
problema: https://codeforces.com/problemset/problem/580/C
original: Kefa and Park
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  gato: lista  # 1d list
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
entrada: |
  8 1
  1 0 1 1 0 1 0 1
  1 2
  1 3
  2 4
  2 5
  3 6
  5 7
  5 8
salida: |
  3
--- */
// Al bajar por el árbol se cuentan los gatos seguidos: si pasan de m, por ahí no se sigue. Suma cada hoja a la que se llega.
#include <bits/stdc++.h>
using namespace std;

int m, llega = 0;
vector<int> gato;
vector<vector<int>> adj;

void baja(int u, int padre, int seguidos) {
    seguidos = gato[u] ? seguidos + 1 : 0;
    if (seguidos > m) return;
    bool hoja = true;
    for (int v : adj[u])
        if (v != padre) {
            hoja = false;
            baja(v, u, seguidos);
        }
    if (hoja) llega++;
}

int main() {
    int n;
    cin >> n >> m;
    gato.resize(n + 1);
    adj.resize(n + 1);
    for (int u = 1; u <= n; u++) cin >> gato[u];
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    baja(1, 0, 0);
    cout << llega << "\n";
}
