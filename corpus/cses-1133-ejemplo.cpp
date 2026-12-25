/* ---
titulo: La suma de distancias desde cada nodo
problema: https://cses.fi/problemset/task/1133
original: Tree Distances II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  tam: lista  # 1d cuenta list
  suma: lista  # 1d cuenta list
entrada: |
  6
  1 2
  1 3
  3 4
  3 5
  5 6
salida: |
  9 13 7 11 9 13
--- */
// Al pasar la raíz de u a su hijo v, los del subárbol de v quedan 1 más cerca y los demás, 1 más lejos.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> adj;
vector<int> tam;
vector<long long> suma;

void baja(int u, int p, int hondo) {
    tam[u] = 1;
    suma[1] += hondo;
    for (int v : adj[u]) {
        if (v == p) continue;
        baja(v, u, hondo + 1);
        tam[u] += tam[v];
    }
}

void mueve(int u, int p) {
    for (int v : adj[u]) {
        if (v == p) continue;
        suma[v] = suma[u] - tam[v] + (n - tam[v]);
        mueve(v, u);
    }
}

int main() {
    cin >> n;
    adj.resize(n + 1);
    tam.resize(n + 1);
    suma.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    baja(1, 0, 0);
    mueve(1, 0);
    for (int u = 1; u <= n; u++) cout << suma[u] << " ";
    cout << "\n";
}
