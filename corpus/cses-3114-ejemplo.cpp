/* ---
titulo: De a a b, pasando por alguna moneda
problema: https://cses.fi/problemset/task/3114
original: Tree Coin Collecting I
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hondo: lista  # 1d list
  cerca: lista  # 1d list raiz_negativa
  sube: rejilla  # 2d dos_indices list salto_binario
  minimo: rejilla  # 2d dos_indices list
  cola: cola  # 1d deque mengua
entrada: |
  6 3
  0 0 0 1 0 0
  1 2
  1 3
  3 4
  2 5
  5 6
  5 6
  6 3
  4 1
salida: |
  9
  6
  2
--- */
// El camino de a a b no se puede evitar; solo falta desviarse a por la moneda más cercana a él y volver. Un BFS desde todas las monedas dice lo cerca que está cada
// nodo, y con saltos de potencias de dos se busca el que más cerca está de los del camino.
#include <bits/stdc++.h>
using namespace std;

const int LOG = 4;                              // en el juez, 18

int n, q;
vector<vector<int>> ady;
vector<int> hondo, cerca;
int sube[LOG][16], minimo[LOG][16];             // allí, 200001 nodos. minimo[k][u]: de u a su antepasado 2^k, sin contarlo a él

void dfs(int u, int padre) {
    sube[0][u] = padre;
    minimo[0][u] = cerca[u];
    for (int k = 1; k < LOG; k++) {
        int a = sube[k - 1][u];
        sube[k][u] = sube[k - 1][a];
        minimo[k][u] = min(minimo[k - 1][u], minimo[k - 1][a]);
    }
    for (int v : ady[u])
        if (v != padre) {
            hondo[v] = hondo[u] + 1;
            dfs(v, u);
        }
}

int main() {
    cin >> n >> q;
    ady.resize(n + 1);
    hondo.resize(n + 1);
    cerca.assign(n + 1, -1);
    queue<int> cola;
    for (int u = 1; u <= n; u++) {
        int c;
        cin >> c;
        if (c) cerca[u] = 0, cola.push(u);
    }
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    while (!cola.empty()) {
        int u = cola.front();
        cola.pop();
        for (int v : ady[u]) if (cerca[v] < 0) cerca[v] = cerca[u] + 1, cola.push(v);
    }
    for (int k = 0; k < LOG; k++) minimo[k][0] = INT_MAX;
    dfs(1, 0);
    while (q--) {
        int a, b, mejor = INT_MAX;
        cin >> a >> b;
        int largo = hondo[a] + hondo[b];
        if (hondo[a] < hondo[b]) swap(a, b);
        for (int k = LOG - 1; k >= 0; k--)
            if (hondo[a] - (1 << k) >= hondo[b]) mejor = min(mejor, minimo[k][a]), a = sube[k][a];
        for (int k = LOG - 1; k >= 0; k--)
            if (sube[k][a] != sube[k][b]) {
                mejor = min({mejor, minimo[k][a], minimo[k][b]});
                a = sube[k][a];
                b = sube[k][b];
            }
        if (a != b) mejor = min({mejor, cerca[a], cerca[b]}), a = sube[0][a];
        mejor = min(mejor, cerca[a]);
        cout << largo - 2 * hondo[a] + 2 * mejor << "\n";
    }
}
