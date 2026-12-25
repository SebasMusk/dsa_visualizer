/* ---
titulo: ¿Se puede llegar de a a b?
problema: https://cses.fi/problemset/task/2143
original: Reachability Queries
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  bajo: lista  # 1d list
  grupo: lista  # 1d list raiz_negativa
  pila: pila  # 1d crece list mengua
  son: cubetas  # 2d_desigual fila_crece filas_ajenas list no_nodos recorre_fila
  llega: rejilla  # dos_indices list textos
entrada: |
  6 6 4
  1 2
  2 3
  3 1
  3 4
  5 4
  4 6
  2 6
  6 2
  1 3
  5 1
salida: |
  YES
  NO
  YES
  NO
--- */
// Los que se alcanzan unos a otros llegan a los mismos sitios: se juntan en uno (Tarjan). Lo que queda no tiene ciclos, y Tarjan numera cada
// grupo después de los que alcanza. Así, a donde llega uno es la unión de a donde llegan sus vecinos: un | de bitsets.
#include <bits/stdc++.h>
using namespace std;

const int N = 8;                                // en el juez, 50000

int n, m, q, reloj, grupos;
vector<vector<int>> ady;
vector<int> num, bajo, grupo, pila;

void dfs(int u) {
    num[u] = bajo[u] = ++reloj;
    pila.push_back(u);
    for (int v : ady[u]) {
        if (!num[v]) dfs(v);
        if (grupo[v] < 0) bajo[u] = min(bajo[u], bajo[v]);
    }
    if (bajo[u] < num[u]) return;
    while (grupo[u] < 0) {
        grupo[pila.back()] = grupos;
        pila.pop_back();
    }
    grupos++;
}

int main() {
    cin >> n >> m >> q;
    ady.resize(n + 1);
    num.resize(n + 1);
    bajo.resize(n + 1);
    grupo.assign(n + 1, -1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
    }
    for (int u = 1; u <= n; u++) if (!num[u]) dfs(u);
    vector<vector<int>> son(grupos);
    for (int u = 1; u <= n; u++) son[grupo[u]].push_back(u);
    vector<bitset<N>> llega(grupos);
    for (int g = 0; g < grupos; g++) {
        llega[g][g] = 1;
        for (int u : son[g]) for (int v : ady[u]) llega[g] |= llega[grupo[v]];
    }
    while (q--) {
        int a, b;
        cin >> a >> b;
        cout << (llega[grupo[a]][grupo[b]] ? "YES" : "NO") << "\n";
    }
}
