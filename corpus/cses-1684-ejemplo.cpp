/* ---
titulo: La pizza gigante: 2-SAT
problema: https://cses.fi/problemset/task/1684
original: Giant Pizza
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  comp: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  4 3
  + 1 + 2
  - 1 + 3
  - 2 - 3
  + 1 - 3
salida: |
  + - +
--- */
// «a o b» son dos flechas: si no a, entonces b; si no b, entonces a. No hay solución
// si x y no x acaban en la misma componente fuerte. Si no, gana la que Tarjan cierra antes.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj = 0, comps = 0;
vector<vector<int>> adj;                    // 2·i: el ingrediente i sí;  2·i + 1: no
vector<int> num, low, comp, pila;

void dfs(int u) {
    num[u] = low[u] = ++reloj;
    pila.push_back(u);
    for (int v : adj[u]) {
        if (!num[v]) dfs(v);
        if (!comp[v]) low[u] = min(low[u], low[v]);
    }
    if (low[u] != num[u]) return;
    comps++;
    while (!comp[u]) {
        comp[pila.back()] = comps;
        pila.pop_back();
    }
}

int main() {
    cin >> m >> n;
    adj.resize(2 * n);
    num.resize(2 * n);
    low.resize(2 * n);
    comp.resize(2 * n);
    while (m--) {
        char s1, s2;
        int x, y;
        cin >> s1 >> x >> s2 >> y;
        int a = 2 * (x - 1) + (s1 == '-'), b = 2 * (y - 1) + (s2 == '-');
        adj[a ^ 1].push_back(b);
        adj[b ^ 1].push_back(a);
    }
    for (int u = 0; u < 2 * n; u++)
        if (!num[u]) dfs(u);
    string gusto;
    for (int i = 0; i < n; i++) {
        if (comp[2 * i] == comp[2 * i + 1]) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }
        gusto += comp[2 * i] < comp[2 * i + 1] ? "+ " : "- ";
    }
    cout << gusto << "\n";
}
