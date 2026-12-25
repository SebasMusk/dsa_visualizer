/* ---
titulo: Flujo máximo con BFS: Edmonds-Karp
problema: https://cses.fi/problemset/task/1694
original: Download Speed
tema: flujos
nivel: 2
autor: ejemplo
vistas:
  cap: matriz  # 2d cuenta dos_indices list matriz
  padre: lista  # 1d list salta
  q: cola  # 1d deque mengua
entrada: |
  4 5
  1 2 3
  2 4 2
  1 3 4
  3 4 5
  2 3 3
salida: |
  7
--- */
// Mientras haya un camino con hueco de 1 a n, se manda por él todo lo que quepa.
// cap[v][u] crece lo mismo que baja cap[u][v]: así, un camino posterior puede deshacer lo hecho.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> cap(n + 1, vector<int>(n + 1));
    while (m--) {
        int a, b, c;
        cin >> a >> b >> c;
        cap[a][b] += c;
    }
    int total = 0;
    while (true) {
        vector<int> padre(n + 1);
        padre[1] = 1;
        queue<int> q;
        q.push(1);
        while (!q.empty() && !padre[n]) {
            int u = q.front();
            q.pop();
            for (int v = 1; v <= n; v++) {
                if (padre[v] || cap[u][v] == 0) continue;
                padre[v] = u;
                q.push(v);
            }
        }
        if (!padre[n]) break;
        int cabe = INT_MAX;
        for (int v = n; v != 1; v = padre[v]) cabe = min(cabe, cap[padre[v]][v]);
        for (int v = n; v != 1; v = padre[v]) {
            cap[padre[v]][v] -= cabe;
            cap[v][padre[v]] += cabe;
        }
        total += cabe;
    }
    cout << total << "\n";
}
