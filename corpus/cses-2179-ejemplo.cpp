/* ---
titulo: Que de cada nodo salga un número par
problema: https://cses.fi/problemset/task/2179
original: Even Outdegree Edges
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  visto: lista  # 1d list
  salen: lista  # 1d cuenta list
  sentido: lista  # 2d crece parejas tuple_list
entrada: |
  5 6
  1 2
  2 3
  1 3
  3 4
  4 5
  2 5
salida: |
  3 1
  5 2
  5 4
  3 4
  2 3
  2 1
--- */
// Las aristas que no son del árbol, como sea. Luego, de abajo arriba, cada nodo decide la que le une a su padre: si le salen impares, la saca él; si no, que la saque
// el padre. Todos quedan pares menos quizá la raíz, y entonces es que las aristas de su trozo son impares.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> ady;
vector<int> visto, salen;
vector<pair<int, int>> sentido;

void pon(int a, int b) {
    sentido.push_back({a, b});
    salen[a]++;
}

void dfs(int u, int padre) {
    visto[u] = 1;                               // 1: abierto, 2: acabado
    for (int v : ady[u]) {
        if (!visto[v]) dfs(v, u);
        else if (v != padre && visto[v] == 1) pon(u, v);        // a un antepasado
    }
    visto[u] = 2;
    if (!padre) return;
    if (salen[u] % 2) pon(u, padre);
    else pon(padre, u);
}

int main() {
    cin >> n >> m;
    ady.resize(n + 1);
    visto.resize(n + 1);
    salen.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    bool bien = true;
    for (int u = 1; u <= n; u++) {
        if (visto[u]) continue;
        dfs(u, 0);
        if (salen[u] % 2) bien = false;
    }
    if (!bien) cout << "IMPOSSIBLE\n";
    else for (auto [a, b] : sentido) cout << a << " " << b << "\n";
}
