/* ---
titulo: El ciclo más corto
problema: https://cses.fi/problemset/task/1707
original: Graph Girth
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: lista  # 1d list raiz_negativa
  padre: lista  # 1d list
  q: cola  # 1d deque mengua
entrada: |
  6 7
  1 2
  2 3
  3 4
  4 1
  4 5
  5 6
  6 3
salida: |
  4
--- */
// Un BFS desde cada nodo. Cuando se llega a uno que ya tenía distancia por otro lado, se ha cerrado un ciclo: lo que mide es la suma de las dos distancias más
// uno. Desde un nodo del ciclo más corto sale justo él.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> ady(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    int mejor = INT_MAX;
    for (int s = 1; s <= n; s++) {
        vector<int> dist(n + 1, -1), padre(n + 1);
        queue<int> q;
        dist[s] = 0;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int v : ady[u]) {
                if (dist[v] < 0) {
                    dist[v] = dist[u] + 1;
                    padre[v] = u;
                    q.push(v);
                } else if (v != padre[u]) mejor = min(mejor, dist[u] + dist[v] + 1);
            }
        }
    }
    cout << (mejor == INT_MAX ? -1 : mejor) << "\n";
}
