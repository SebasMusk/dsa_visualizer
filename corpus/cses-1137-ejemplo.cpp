/* ---
titulo: Sumas en un subárbol: recorrido de Euler
problema: https://cses.fi/problemset/task/1137
original: Subtree Queries
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  entra: lista  # 1d list
  sale: lista  # 1d list
  valor: lista  # 1d list
  bit: fenwick  # 1d cuenta list lowbit1
entrada: |
  5 3
  4 2 5 2 1
  1 2
  1 3
  3 4
  3 5
  2 3
  1 5 3
  2 3
salida: |
  8
  10
--- */
// En el orden en que los visita el DFS, los nodos de un subárbol van seguidos: de entra[u] a sale[u].
// Así, sumar un subárbol es sumar un tramo de una lista, y eso lo hace un Fenwick.
#include <bits/stdc++.h>
using namespace std;

int n, q, reloj = 0;
vector<vector<int>> adj;
vector<int> entra, sale;
vector<long long> valor, bit;

void suma(int i, long long x) {
    for (; i <= n; i += i & -i) bit[i] += x;
}

long long hasta(int i) {
    long long s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

void dfs(int u, int p) {
    entra[u] = ++reloj;
    for (int v : adj[u])
        if (v != p) dfs(v, u);
    sale[u] = reloj;
}

int main() {
    cin >> n >> q;
    adj.resize(n + 1);
    entra.resize(n + 1);
    sale.resize(n + 1);
    valor.resize(n + 1);
    bit.resize(n + 1);
    for (int u = 1; u <= n; u++) cin >> valor[u];
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    dfs(1, 0);
    for (int u = 1; u <= n; u++) suma(entra[u], valor[u]);
    while (q--) {
        int tipo, u;
        cin >> tipo >> u;
        if (tipo == 1) {
            long long x;
            cin >> x;
            suma(entra[u], x - valor[u]);
            valor[u] = x;
        } else cout << hasta(sale[u]) - hasta(entra[u] - 1) << "\n";
    }
}
