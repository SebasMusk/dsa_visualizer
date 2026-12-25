/* ---
titulo: El centroide de un árbol
problema: https://cses.fi/problemset/task/2079
original: Finding a Centroid
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  tam: lista  # 1d cuenta list
entrada: |
  8
  1 2
  1 3
  3 4
  3 5
  5 6
  5 7
  7 8
salida: |
  3
--- */
// El nodo que, al quitarlo, no deja ningún trozo de más de la mitad. Se baja siempre hacia el hijo que pesa demasiado.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> adj;
vector<int> tam;

void mide(int u, int p) {
    tam[u] = 1;
    for (int v : adj[u]) {
        if (v == p) continue;
        mide(v, u);
        tam[u] += tam[v];
    }
}

int centroide(int u, int p) {
    for (int v : adj[u])
        if (v != p && tam[v] > n / 2) return centroide(v, u);
    return u;
}

int main() {
    cin >> n;
    adj.resize(n + 1);
    tam.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    mide(1, 0);
    cout << centroide(1, 0) << "\n";
}
