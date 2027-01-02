/* ---
titulo: Recoger monedas: DP sobre las componentes
problema: https://cses.fi/problemset/task/1686
original: Coin Collector
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  moneda: lista  # 1d list
  mejor: lista  # 1d list
  num: lista  # 1d list
  low: lista  # 1d list
  pila: pila  # 1d crece list
entrada: |
  5 5
  4 5 2 7 3
  1 2
  2 1
  1 3
  2 4
  5 4
salida: |
  16
--- */
// Dentro de una componente fuerte se cogen todas las monedas. Lo que queda no tiene ciclos,
// y Tarjan cierra las componentes al revés del orden topológico: al cerrar una, las de después ya están hechas.
#include <bits/stdc++.h>
using namespace std;

int n, m, reloj = 0;
vector<vector<int>> adj;
vector<long long> moneda, mejor;            // mejor: lo máximo empezando en la componente de u
vector<int> num, low, pila;

void dfs(int u) {
    num[u] = low[u] = ++reloj;
    pila.push_back(u);
    for (int v : adj[u]) {
        if (!num[v]) dfs(v);
        if (!mejor[v]) low[u] = min(low[u], low[v]);
    }
    if (low[u] != num[u]) return;
    auto ini = find(pila.begin(), pila.end(), u);
    long long suma = 0, luego = 0;
    for (auto it = ini; it != pila.end(); ++it) {
        suma += moneda[*it];
        for (int v : adj[*it]) luego = max(luego, mejor[v]);
    }
    for (auto it = ini; it != pila.end(); ++it) mejor[*it] = suma + luego;
    pila.erase(ini, pila.end());
}

int main() {
    cin >> n >> m;
    adj.resize(n + 1);
    moneda.resize(n + 1);
    mejor.resize(n + 1);
    num.resize(n + 1);
    low.resize(n + 1);
    for (int u = 1; u <= n; u++) cin >> moneda[u];
    while (m--) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
    }
    for (int u = 1; u <= n; u++)
        if (!num[u]) dfs(u);
    cout << *max_element(mejor.begin(), mejor.end()) << "\n";
}
