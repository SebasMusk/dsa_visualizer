/* ---
titulo: BFS y camino más corto
problema: https://cses.fi/problemset/task/1667
original: Message Route
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: lista  # 1d list
  padre: lista  # 1d list salta
  q: cola  # 1d deque mengua
  path: lista  # 1d crece list revuelve
entrada: |
  6 7
  1 2
  1 3
  2 4
  3 4
  3 5
  4 6
  5 6
salida: |
  4
  1 2 4 6
--- */
// El BFS mira primero a los que están a un paso, luego a los de dos… Cuando llega a uno por primera vez, ese es el camino más corto. Apuntando desde dónde se llegó a cada
// uno, el camino sale volviendo desde el final.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    vector<int> dist(n + 1, -1), padre(n + 1, 0);
    queue<int> q;
    q.push(1);
    dist[1] = 0;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (dist[v] != -1) continue;
            dist[v] = dist[u] + 1;
            padre[v] = u;
            q.push(v);
        }
    }
    if (dist[n] == -1) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    vector<int> path;
    for (int x = n; x; x = padre[x]) path.push_back(x);
    reverse(path.begin(), path.end());
    cout << path.size() << "\n";
    for (int x : path) cout << x << " ";
    cout << "\n";
}
