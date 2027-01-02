/* ---
titulo: Componentes fuertes con Tarjan
problema: https://cses.fi/problemset/task/1683
original: Planets and Kingdoms
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  comp: lista  # 1d list
  pila: pila  # 1d mengua stack
entrada: |
  6 7
  1 2
  2 3
  3 1
  3 4
  4 5
  5 4
  6 5
salida: |
  3
  2 2 2 1 1 3
--- */
// low[u]: lo más antiguo a lo que se llega desde u sin salir de la pila. Si es él mismo, u cierra una componente.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj = 0, comps = 0;
vector<vector<int>> adj;
vector<int> num, low, comp;
stack<int> pila;

void dfs(int u) {
    num[u] = low[u] = ++reloj;
    pila.push(u);
    for (int v : adj[u]) {
        if (!num[v]) {
            dfs(v);
            low[u] = min(low[u], low[v]);
        } else if (!comp[v]) {              // sigue en la pila
            low[u] = min(low[u], num[v]);
        }
    }
    if (low[u] != num[u]) return;
    comps++;
    int v;
    do {
        v = pila.top();
        pila.pop();
        comp[v] = comps;
    } while (v != u);
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    num.resize(n + 1);
    low.resize(n + 1);
    comp.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }
    for (int u = 1; u <= n; u++)
        if (!num[u]) dfs(u);
    cout << comps << "\n";
    for (int u = 1; u <= n; u++) cout << comp[u] << " ";
    cout << "\n";
}
