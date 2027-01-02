/* ---
titulo: ¿Se puede ir en exactamente x pasos?
problema: https://cses.fi/problemset/task/3357
original: Fixed Length Walk Queries
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: cubetas  # 2d_desigual list no_nodos
  d: rejilla  # 2d dos_indices list parejas
  cola: cola  # 2d deque mengua parejas
entrada: |
  4 4 5
  1 2
  2 3
  3 1
  3 4
  1 4 2
  1 4 1
  1 4 3
  1 1 3
  4 4 1
salida: |
  YES
  NO
  YES
  YES
  NO
--- */
// Se puede perder el tiempo yendo y volviendo por una arista, de dos en dos pasos. Así que basta saber lo mínimo que se tarda en un número par y en uno impar de
// pasos: un BFS desde cada nodo en el que cada sitio cuenta dos veces.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, q;
    cin >> n >> m >> q;
    vector<vector<int>> ady(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    vector<vector<array<int, 2>>> dist(n + 1);          // dist[s][v]: en pares y en impares; se calcula la primera vez que hace falta
    while (q--) {
        int a, b, x;
        cin >> a >> b >> x;
        auto& d = dist[a];
        if (d.empty()) {
            d.assign(n + 1, {INT_MAX, INT_MAX});
            queue<pair<int, int>> cola;
            d[a][0] = 0;
            cola.push({a, 0});
            while (!cola.empty()) {
                auto [u, par] = cola.front();
                cola.pop();
                for (int v : ady[u])
                    if (d[v][!par] == INT_MAX) {
                        d[v][!par] = d[u][par] + 1;
                        cola.push({v, !par});
                    }
            }
        }
        cout << (d[b][x % 2] <= x ? "YES" : "NO") << "\n";
    }
}
