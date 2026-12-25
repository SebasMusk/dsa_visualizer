/* ---
titulo: Calles de un solo sentido, y poder ir a todas partes
problema: https://cses.fi/problemset/task/2177
original: Strongly Connected Edges
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  entra: lista  # 1d list
  bajo: lista  # 1d list
  sentido: lista  # 2d crece parejas tuple_list
entrada: |
  5 6
  1 2
  2 3
  3 1
  3 4
  4 5
  5 1
salida: |
  1 2
  2 3
  3 1
  3 4
  4 5
  5 1
--- */
// Se recorre en profundidad: las aristas del árbol hacia abajo, y las que vuelven a un antepasado, hacia arriba. Funciona si no hay puentes: por debajo de cada
// arista del árbol tiene que haber alguna que suba más.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj;
vector<vector<int>> ady;
vector<int> entra, bajo;
vector<pair<int, int>> sentido;
bool puente;

void dfs(int u, int padre) {
    entra[u] = bajo[u] = ++reloj;
    for (int v : ady[u]) {
        if (v == padre) continue;
        if (!entra[v]) {
            sentido.push_back({u, v});
            dfs(v, u);
            bajo[u] = min(bajo[u], bajo[v]);
            if (bajo[v] > entra[u]) puente = true;
        } else if (entra[v] < entra[u]) {
            sentido.push_back({u, v});
            bajo[u] = min(bajo[u], entra[v]);
        }
    }
}

int main() {
    cin >> n >> m;
    ady.resize(n + 1);
    entra.resize(n + 1);
    bajo.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    dfs(1, 0);
    if (puente || reloj < n) cout << "IMPOSSIBLE\n";
    else for (auto [a, b] : sentido) cout << a << " " << b << "\n";
}
