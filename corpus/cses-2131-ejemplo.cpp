/* ---
titulo: Elegir casillas, tantas por fila y por columna, que valgan lo máximo
problema: https://cses.fi/problemset/task/2131
original: Grid Puzzle II
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  aristas: tabla  # crece de_un_grafo structs
  g: grafo  # 2d_desigual fila_crece list no_nodos recorre_fila vecinos
  dist: lista  # 1d list
  por: lista  # 1d list
  dentro: lista  # 1d list no_enteros
  q: cola  # 1d deque mengua
  fila: texto  # str texto
entrada: |
  2
  1 1
  1 1
  3 5
  4 2
salida: |
  9
  .X
  X.
--- */
// De cada fila salen tantas unidades de flujo como casillas hay que elegir, y a cada columna llegan las suyas; por una casilla pasa una, y resta lo que vale. El flujo de coste mínimo es la
// mejor elección, si cabe todo.
#include <bits/stdc++.h>
using namespace std;

struct Arista {
    int a, cabe, coste;
};
vector<Arista> aristas;
vector<vector<int>> g;

void une(int u, int v, int cabe, int coste) {   // la de ida es par, y la de vuelta la siguiente
    g[u].push_back(aristas.size());
    aristas.push_back({v, cabe, coste});
    g[v].push_back(aristas.size());
    aristas.push_back({u, 0, -coste});
}

int main() {
    int n, faltan = 0, coste = 0;
    cin >> n;
    int s = 2 * n, t = 2 * n + 1;
    g.resize(2 * n + 2);
    for (int i = 0; i < 2 * n; i++) {
        int k;
        cin >> k;
        if (i < n) une(s, i, k, 0), faltan += k;
        else une(i, t, k, 0);
    }
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            int c;
            cin >> c;
            une(i, n + j, 1, -c);
        }
    while (faltan) {
        vector<int> dist(2 * n + 2, INT_MAX), por(2 * n + 2, -1);
        vector<bool> dentro(2 * n + 2);
        queue<int> q;
        dist[s] = 0;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            dentro[u] = false;
            for (int i : g[u]) {
                auto [v, cabe, c] = aristas[i];
                if (!cabe || dist[u] + c >= dist[v]) continue;
                dist[v] = dist[u] + c;
                por[v] = i;
                if (!dentro[v]) q.push(v);
                dentro[v] = true;
            }
        }
        if (dist[t] == INT_MAX) break;
        for (int v = t; v != s; v = aristas[por[v] ^ 1].a) {
            aristas[por[v]].cabe--;
            aristas[por[v] ^ 1].cabe++;
        }
        faltan--;
        coste += dist[t];
    }
    if (faltan) {
        cout << "-1\n";
        return 0;
    }
    cout << -coste << "\n";
    for (int i = 0; i < n; i++) {
        string fila(n, '.');
        for (int k : g[i])
            if (k % 2 == 0 && !aristas[k].cabe) fila[aristas[k].a - n] = 'X';
        cout << fila << "\n";
    }
}
