/* ---
titulo: Lo que suma el camino hasta la raíz
problema: https://cses.fi/problemset/task/1138
original: Path Queries
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  entra: lista  # 1d list
  sale: lista  # 1d list
  bit: fenwick  # 1d cuenta list lowbit1
  valor: lista  # 1d list
entrada: |
  5 3
  4 2 5 2 1
  1 2
  1 3
  3 4
  3 5
  2 4
  1 3 2
  2 4
salida: |
  11
  8
--- */
// El valor de un nodo cuenta para todos los que tiene debajo, y en el orden de visita esos van seguidos. Cambiar un nodo es
// sumar algo a un tramo, y preguntar por un camino, mirar una sola posición: un Fenwick de diferencias.
#include <bits/stdc++.h>
using namespace std;

int n, q, reloj;
vector<vector<int>> g;
vector<int> entra, sale;
vector<long long> bit;

void suma(int i, long long x) { for (; i <= n; i += i & -i) bit[i] += x; }
long long mira(int i) {
    long long total = 0;
    for (; i > 0; i -= i & -i) total += bit[i];
    return total;
}

void dfs(int u, int padre) {
    entra[u] = ++reloj;
    for (int v : g[u]) if (v != padre) dfs(v, u);
    sale[u] = reloj;
}

int main() {
    cin >> n >> q;
    g.resize(n + 1);
    entra.resize(n + 1);
    sale.resize(n + 1);
    bit.resize(n + 2);
    vector<long long> valor(n + 1);
    for (int u = 1; u <= n; u++) cin >> valor[u];
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    dfs(1, 0);
    auto cambia = [&](int u, long long x) {
        suma(entra[u], x);
        suma(sale[u] + 1, -x);
    };
    for (int u = 1; u <= n; u++) cambia(u, valor[u]);
    while (q--) {
        int que, s;
        cin >> que >> s;
        if (que == 1) {
            long long x;
            cin >> x;
            cambia(s, x - valor[s]);
            valor[s] = x;
        } else {
            cout << mira(entra[s]) << "\n";
        }
    }
}
