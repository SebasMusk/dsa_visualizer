/* ---
titulo: De a a b, recogiendo todas las monedas
problema: https://cses.fi/problemset/task/3149
original: Tree Coin Collecting II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sube: rejilla  # 2d dos_indices list
  moneda: lista  # 1d list
  hondo: lista  # 1d list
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
// Enraizando en una moneda, a ese trozo pertenecen los que tienen alguna debajo. Lo que hay de un nodo a otro lo dice su antepasado común, con saltos de potencias de dos.
#include <bits/stdc++.h>
using namespace std;

int n, q, LOG;
vector<vector<int>> ady, sube;                  // sube[k][u]: su antepasado 2^k
vector<int> moneda, hondo, entrada;             // entrada[u]: el primero del trozo que se encuentra subiendo desde u
int aristas;

void dfs(int u) {
    for (int v : ady[u])
        if (v != sube[0][u]) {
            sube[0][v] = u;
            hondo[v] = hondo[u] + 1;
            dfs(v);
            moneda[u] |= moneda[v];
        }
}

void baja(int u) {
    entrada[u] = moneda[u] ? u : entrada[sube[0][u]];
    if (moneda[u] && sube[0][u]) aristas++;
    for (int v : ady[u]) if (v != sube[0][u]) baja(v);
}

int comun(int a, int b) {
    if (hondo[a] < hondo[b]) swap(a, b);
    for (int k = LOG - 1; k >= 0; k--)
        if (hondo[a] - (1 << k) >= hondo[b]) a = sube[k][a];
    for (int k = LOG - 1; k >= 0; k--)
        if (sube[k][a] != sube[k][b]) a = sube[k][a], b = sube[k][b];
    return a == b ? a : sube[0][a];
}

int main() {
    cin >> n >> q;
    LOG = __lg(n) + 1;
    ady.resize(n + 1);
    moneda.resize(n + 1);
    hondo.resize(n + 1);
    entrada.resize(n + 1);
    sube.assign(LOG, vector<int>(n + 1));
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
    for (int k = 1; k < LOG; k++)
        for (int u = 1; u <= n; u++) sube[k][u] = sube[k - 1][sube[k - 1][u]];
    while (q--) {
        int a, b;
        cin >> a >> b;
        int x = entrada[a], y = entrada[b];
        int fuera = hondo[a] - hondo[x] + hondo[b] - hondo[y], entre = hondo[x] + hondo[y] - 2 * hondo[comun(x, y)];
        cout << fuera + 2 * aristas - entre << "\n";
    }
}
