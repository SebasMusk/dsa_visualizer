/* ---
titulo: El cartero: circuito de Euler
problema: https://cses.fi/problemset/task/1691
original: Mail Delivery
tema: flujos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d fila_borra fila_crece list recorre_fila vecinos
  pila: pila  # 1d crece list mengua solo_el_final
  circuito: lista  # 1d crece list
entrada: |
  6 8
  1 2
  1 3
  2 3
  2 4
  2 6
  3 5
  3 6
  4 5
salida: |
  1 3 6 2 4 5 3 2 1
--- */
// Hierholzer: se avanza sin repetir calle hasta quedarse atascado, y entonces se va apuntando el camino de vuelta.
// Solo se puede si de cada cruce sale un número par de calles y todas están conectadas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<set<int>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].insert(b);
        adj[b].insert(a);
    }
    for (int u = 1; u <= n; u++) {
        if (adj[u].size() % 2 == 0) continue;
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    vector<int> pila = {1}, circuito;
    while (!pila.empty()) {
        int u = pila.back();
        if (adj[u].empty()) {
            circuito.push_back(u);
            pila.pop_back();
        } else {
            int v = *adj[u].begin();
            adj[u].erase(v);
            adj[v].erase(u);
            pila.push_back(v);
        }
    }
    if ((int)circuito.size() != m + 1) cout << "IMPOSSIBLE\n";
    else for (int u : circuito) cout << u << " ";
    cout << "\n";
}
