/* ---
titulo: Ir de a a b sin pisar c
problema: https://cses.fi/problemset/task/1705
original: Forbidden Cities
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hijos: grafo  # 2d_desigual fila_crece list
  entra: lista  # 1d list
  sale: lista  # 1d list
  bajo: lista  # 1d list
entrada: |
  6 6 4
  1 2
  2 3
  3 1
  3 4
  4 5
  4 6
  1 5 4
  5 6 4
  1 4 2
  2 4 3
salida: |
  NO
  NO
  YES
  NO
--- */
// Al quitar c, los hijos de c en el recorrido que no tienen cómo subir más arriba se quedan sueltos con lo suyo. Se mira en qué trozo cae a y en cuál b: el de uno de esos
// hijos, o el de fuera.
#include <bits/stdc++.h>
using namespace std;

int n, m, q, reloj;
vector<vector<int>> ady, hijos;
vector<int> entra, sale, bajo;                  // bajo[u]: lo más arriba que se llega desde lo de u con una arista

void dfs(int u, int padre) {
    entra[u] = bajo[u] = ++reloj;
    for (int v : ady[u]) {
        if (v == padre) continue;
        if (entra[v]) bajo[u] = min(bajo[u], entra[v]);
        else {
            hijos[u].push_back(v);
            dfs(v, u);
            bajo[u] = min(bajo[u], bajo[v]);
        }
    }
    sale[u] = reloj;
}

int trozo(int a, int c) {                       // sin c, ¿con quién se queda a? 0 es el de fuera
    if (entra[a] < entra[c] || entra[a] > sale[c]) return 0;
    auto it = upper_bound(hijos[c].begin(), hijos[c].end(), entra[a], [](int t, int v) { return t < entra[v]; });
    int hijo = *prev(it);                       // el hijo de c por el que se baja hasta a
    return bajo[hijo] < entra[c] ? 0 : hijo;
}

int main() {
    cin >> n >> m >> q;
    ady.resize(n + 1);
    hijos.resize(n + 1);
    entra.resize(n + 1);
    sale.resize(n + 1);
    bajo.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    dfs(1, 0);
    while (q--) {
        int a, b, c;
        cin >> a >> b >> c;
        bool puede = a != c && b != c && trozo(a, c) == trozo(b, c);
        cout << (puede ? "YES" : "NO") << "\n";
    }
}
