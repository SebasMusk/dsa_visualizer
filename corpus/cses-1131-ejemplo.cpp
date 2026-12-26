/* ---
titulo: El camino más largo: diámetro con dos BFS
problema: https://cses.fi/problemset/task/1131
original: Tree Diameter
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: lista  # 1d list
  cola: cola  # 1d deque mengua
entrada: |
  7
  1 2
  1 3
  3 4
  3 5
  5 6
  6 7
salida: |
  5
--- */
// El nodo más lejano a cualquiera es un extremo del camino más largo; el más lejano a él, el otro.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> adj;

pair<int, int> mas_lejano(int s) {          // quién es, y a qué distancia
    vector<int> dist(n + 1, -1);
    queue<int> cola;
    dist[s] = 0;
    cola.push(s);
    int u = s;
    while (!cola.empty()) {
        u = cola.front();
        cola.pop();
        for (int v : adj[u])
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                cola.push(v);
            }
    }
    return {u, dist[u]};                    // el último en salir de la cola es el más lejano
}

int main() {
    cin >> n;
    adj.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    int extremo = mas_lejano(1).first;
    cout << mas_lejano(extremo).second << "\n";
}
