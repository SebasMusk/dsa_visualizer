/* ---
titulo: BFS con diccionarios
problema: https://cses.fi/problemset/task/1667
original: Message Route
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # fila_crece map mapa_listas recorre_fila vecinos
  parent: mapa  # map mapa salta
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
// El BFS mira primero a los que están a un paso, luego a los de dos… parent hace dos cosas: dice quién
// está ya visto y desde dónde se llegó a él. El camino sale volviendo desde el final.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    map<int, vector<int>> adj;
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    map<int, int> parent = {{1, 0}};
    queue<int> q;
    q.push(1);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (parent.count(v)) continue;
            parent[v] = u;
            q.push(v);
        }
    }
    if (!parent.count(n)) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    vector<int> path;
    for (int x = n; x != 0; x = parent[x]) path.push_back(x);
    reverse(path.begin(), path.end());
    cout << path.size() << "\n";
    for (int x : path) cout << x << " ";
    cout << "\n";
}
