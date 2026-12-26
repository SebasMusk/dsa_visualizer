/* ---
titulo: DFS con una pila
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list ordena recorre_fila vecinos
  pila: pila  # 1d mengua stack
  visto: lista  # 1d list no_enteros
  orden: lista  # 1d crece list
entrada: |
  7 7
  1 2
  1 3
  2 4
  2 5
  3 6
  5 7
  6 7
salida: |
  1 2 4 5 7 6 3
--- */
// Lo mismo que el DFS recursivo, con la pila a la vista: se saca un nodo y se meten sus vecinos.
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
    stack<int> pila;
    vector<bool> visto(n + 1);
    vector<int> orden;
    pila.push(1);
    while (!pila.empty()) {
        int u = pila.top();
        pila.pop();
        if (visto[u]) continue;
        visto[u] = true;
        orden.push_back(u);
        sort(adj[u].rbegin(), adj[u].rend());   // al revés, para sacar antes el más pequeño
        for (int v : adj[u])
            if (!visto[v]) pila.push(v);
    }
    for (int u : orden) cout << u << " ";
    cout << "\n";
}
