/* ---
titulo: De a a b, recogiendo todas las monedas
problema: https://cses.fi/problemset/task/3149
original: Tree Coin Collecting II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  moneda: lista  # 1d list
  hondo: lista  # 1d list
  padre: lista  # 1d list salta
  entrada: lista  # 1d list
entrada: |
  6 3
  0 1 0 1 0 0
  1 2
  1 3
  3 4
  2 5
  5 6
  5 6
  6 3
  4 2
salida: |
  9
  6
  3
--- */
// Para recoger todas hay que pisar el trozo de árbol que las une, y cada arista suya se anda dos veces, menos las que van de por donde se entra a por donde se sale.
// Enraizando en una moneda, a ese trozo pertenecen los que tienen alguna debajo.
#include <bits/stdc++.h>
using namespace std;

int n, q;
vector<vector<int>> ady;
vector<int> moneda, hondo, padre, entrada;      // entrada[u]: el primero del trozo que se encuentra subiendo desde u
int aristas;

void dfs(int u) {
    for (int v : ady[u])
        if (v != padre[u]) {
            padre[v] = u;
            hondo[v] = hondo[u] + 1;
            dfs(v);
            moneda[u] |= moneda[v];
        }
}

void baja(int u) {
    entrada[u] = moneda[u] ? u : entrada[padre[u]];
    if (moneda[u] && padre[u]) aristas++;
    for (int v : ady[u]) if (v != padre[u]) baja(v);
}

int main() {
    cin >> n >> q;
    ady.resize(n + 1);
    moneda.resize(n + 1);
    hondo.resize(n + 1);
    padre.resize(n + 1);
    entrada.resize(n + 1);
    int raiz = 0;
    for (int u = 1; u <= n; u++) {
        cin >> moneda[u];
        if (moneda[u]) raiz = u;
    }
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    dfs(raiz);
    baja(raiz);
    while (q--) {
        int a, b;
        cin >> a >> b;
        int x = entrada[a], y = entrada[b], total = hondo[a] - hondo[x] + hondo[b] - hondo[y] + 2 * aristas;
        while (x != y) {                        // de x a y, por el árbol; en el juez, con saltos de potencias de dos
            if (hondo[x] < hondo[y]) swap(x, y);
            x = padre[x];
            total--;
        }
        cout << total << "\n";
    }
}
