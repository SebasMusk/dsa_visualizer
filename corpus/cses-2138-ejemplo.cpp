/* ---
titulo: A cuántos se llega desde cada uno: bitset
problema: https://cses.fi/problemset/task/2138
original: Reachable Nodes
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  llega: rejilla  # dos_indices list textos
  hecho: lista  # 1d list no_enteros
entrada: |
  6 7
  1 2
  1 3
  2 4
  3 4
  4 6
  5 3
  5 6
salida: |
  5 3 3 2 4 1
--- */
// llega[u] tiene un 1 por cada vértice al que se llega desde u. Al volver de v, un solo OR añade todos los suyos.
#include <bits/stdc++.h>
using namespace std;

const int N = 8;                               // en el juez, 50001
vector<int> adj[N];
bitset<N> llega[N];
bool hecho[N];

void visita(int u) {
    hecho[u] = true;
    llega[u][u] = 1;
    for (int v : adj[u]) {
        if (!hecho[v]) visita(v);
        llega[u] |= llega[v];
    }
}

int main() {
    int n, m;
    cin >> n >> m;
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }
    for (int u = 1; u <= n; u++) {
        if (!hecho[u]) visita(u);
        cout << llega[u].count() << " ";
    }
}
