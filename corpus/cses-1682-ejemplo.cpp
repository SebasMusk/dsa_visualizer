/* ---
titulo: Desde cualquier ciudad a cualquier otra
problema: https://cses.fi/problemset/task/1682
original: Flight Routes Check
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  ida: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vuelta: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  visitado: lista  # 1d list no_enteros
  pila: pila  # 1d mengua stack
  desde: lista  # 1d fija list no_enteros
  hasta: lista  # 1d fija list no_enteros
entrada: |
  4 5
  1 2
  2 3
  3 1
  1 4
  3 4
salida: |
  NO
  4 1
--- */
// Basta con mirar la ciudad 1: tiene que llegar a todas y todas a ella. Lo segundo es lo mismo con las
// flechas al revés.
#include <bits/stdc++.h>
using namespace std;

int n, m;

vector<bool> alcanza(const vector<vector<int>>& adj) {
    vector<bool> visitado(n + 1);
    stack<int> pila;
    visitado[1] = true;
    pila.push(1);
    while (!pila.empty()) {
        int u = pila.top();
        pila.pop();
        for (int v : adj[u]) {
            if (visitado[v]) continue;
            visitado[v] = true;
            pila.push(v);
        }
    }
    return visitado;
}

int main() {
    cin >> n >> m;
    vector<vector<int>> ida(n + 1), vuelta(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ida[a].push_back(b);
        vuelta[b].push_back(a);
    }
    vector<bool> desde = alcanza(ida), hasta = alcanza(vuelta);
    for (int u = 1; u <= n; u++) {
        if (desde[u] && hasta[u]) continue;
        cout << "NO\n";
        if (!desde[u]) cout << 1 << " " << u << "\n";
        else cout << u << " " << 1 << "\n";
        return 0;
    }
    cout << "YES\n";
}
