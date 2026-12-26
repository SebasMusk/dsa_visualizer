/* ---
titulo: Flujo máximo con Dinic
problema: https://cses.fi/problemset/task/1694
original: Download Speed
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  aristas: tabla  # crece de_un_grafo parejas structs
  adj: grafo  # 2d_desigual dos_indices fila_crece list no_nodos recorre_fila vecinos
  nivel: lista  # 1d list
  ptr: lista  # 1d cuenta list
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
// BFS reparte los nodos por niveles y DFS manda flujo solo de un nivel al siguiente, hasta que no cabe más.
#include <bits/stdc++.h>
using namespace std;

struct Arista {
    int v, cap;
};

int n, m;
vector<Arista> aristas;                     // la i y la i ^ 1 son la misma, de ida y de vuelta
vector<vector<int>> adj;
vector<int> nivel, ptr;

void une(int a, int b, int c) {
    adj[a].push_back(aristas.size());
    aristas.push_back({b, c});
    adj[b].push_back(aristas.size());
    aristas.push_back({a, 0});
}

bool bfs() {
    fill(nivel.begin(), nivel.end(), -1);
    nivel[1] = 0;
    queue<int> q;
    q.push(1);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int i : adj[u]) {
            auto [v, cap] = aristas[i];
            if (cap == 0 || nivel[v] != -1) continue;
            nivel[v] = nivel[u] + 1;
            q.push(v);
        }
    }
    return nivel[n] != -1;
}

int dfs(int u, int llega) {
    if (u == n || llega == 0) return llega;
    for (int& k = ptr[u]; k < (int)adj[u].size(); k++) {      // lo que ya no sirve no se vuelve a mirar
        int i = adj[u][k], v = aristas[i].v;
        if (nivel[v] != nivel[u] + 1) continue;
        int pasa = dfs(v, min(llega, aristas[i].cap));
        if (pasa == 0) continue;
        aristas[i].cap -= pasa;
        aristas[i ^ 1].cap += pasa;
        return pasa;
    }
    return 0;
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    nivel.resize(n + 1);
    while (m--) {
        int a, b, c;
        cin >> a >> b >> c;
        une(a, b, c);
    }
    int total = 0;
    while (bfs()) {
        ptr.assign(n + 1, 0);
        while (int pasa = dfs(1, INT_MAX)) total += pasa;
    }
    cout << total << "\n";
}
