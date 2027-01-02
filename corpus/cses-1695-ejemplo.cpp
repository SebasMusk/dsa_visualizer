/* ---
titulo: Cortar las menos calles posibles
problema: https://cses.fi/problemset/task/1695
original: Police Chase
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  cap: matriz  # 2d cuenta dos_indices list matriz
  padre: lista  # 1d list salta
  calles: aristas  # 2d aristas parejas tuple_list
  q: cola  # 1d deque mengua
  corte: lista  # 2d crece parejas tuple_list
entrada: |
  5 6
  1 2
  1 3
  2 3
  2 4
  3 4
  4 5
salida: |
  1
  4 5
--- */
// Corte mínimo = flujo máximo. Al acabar, hay que cortar las calles que van
// de lo que todavía se alcanza desde 1 a lo que ya no.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> cap;
vector<int> padre;

bool bfs() {
    padre.assign(n + 1, 0);
    padre[1] = 1;
    queue<int> q;
    q.push(1);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v = 1; v <= n; v++) {
            if (padre[v] || cap[u][v] == 0) continue;
            padre[v] = u;
            q.push(v);
        }
    }
    return padre[n];
}

int main() {
    cin >> n >> m;
    cap.assign(n + 1, vector<int>(n + 1));
    vector<pair<int, int>> calles(m);
    for (auto& [a, b] : calles) {
        cin >> a >> b;
        cap[a][b] = cap[b][a] = 1;
    }
    while (bfs()) {
        for (int v = n; v != 1; v = padre[v]) {
            cap[padre[v]][v]--;
            cap[v][padre[v]]++;
        }
    }
    vector<pair<int, int>> corte;           // padre[u] != 0: la última búsqueda ha llegado a u
    for (auto [a, b] : calles)
        if ((padre[a] != 0) != (padre[b] != 0)) corte.push_back({a, b});
    cout << corte.size() << "\n";
    for (auto [a, b] : corte) cout << a << " " << b << "\n";
}
