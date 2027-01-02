/* ---
titulo: Caminos de k aristas: descomposición en centroides
problema: https://cses.fi/problemset/task/2080
original: Fixed-Length Paths I
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  tam: lista  # 1d cuenta list
  cuantos: lista  # 1d cuenta list
  fuera: lista  # 1d list no_enteros
entrada: |
  6 2
  1 2
  2 3
  2 4
  3 5
  5 6
salida: |
  5
--- */
// Los caminos que pasan por el centroide se cuentan juntando ramas: por cada nodo a distancia d,
// los que ya había a distancia k - d. Luego se quita el centroide y se hace lo mismo en cada trozo.
#include <bits/stdc++.h>
using namespace std;

int n, k;
vector<vector<int>> adj;
vector<int> tam, cuantos;                   // cuantos[d]: nodos ya vistos a distancia d del centroide
vector<bool> fuera;
long long total = 0;

int mide(int u, int p) {
    tam[u] = 1;
    for (int v : adj[u])
        if (v != p && !fuera[v]) tam[u] += mide(v, u);
    return tam[u];
}

int centroide(int u, int p, int todos) {
    for (int v : adj[u])
        if (v != p && !fuera[v] && tam[v] > todos / 2) return centroide(v, u, todos);
    return u;
}

void rama(int u, int p, int d, bool suma) {
    if (d > k) return;
    if (suma) cuantos[d]++;
    else total += cuantos[k - d];
    for (int v : adj[u])
        if (v != p && !fuera[v]) rama(v, u, d + 1, suma);
}

void parte(int u) {
    int todos = mide(u, 0);
    if (todos <= k) return;                 // un camino de k aristas pasa por k + 1 nodos: aquí no cabe
    int c = centroide(u, 0, todos);
    fuera[c] = true;
    cuantos.assign(k + 1, 0);
    cuantos[0] = 1;
    for (int v : adj[c]) {
        if (fuera[v]) continue;
        rama(v, c, 1, false);               // primero cuenta y luego se apunta: no junta dos nodos de la misma rama
        rama(v, c, 1, true);
    }
    for (int v : adj[c])
        if (!fuera[v]) parte(v);
}

int main() {
    cin >> n >> k;
    adj.resize(n + 1);
    tam.resize(n + 1);
    fuera.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    parte(1);
    cout << total << "\n";
}
