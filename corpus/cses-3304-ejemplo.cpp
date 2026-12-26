/* ---
titulo: Edificios que se ven desde la izquierda
problema: https://cses.fi/problemset/task/3304
original: Visible Buildings Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  h: lista  # 1d list
  res: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  desde: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
entrada: |
  6 3
  4 1 2 2 3 5
  1 6
  2 5
  3 4
salida: |
  2
  3
  1
--- */
// Las consultas se contestan de la que empieza más a la derecha a la que empieza más a la izquierda. La pila guarda, desde
// cada edificio, los que se ven: el siguiente más alto, el siguiente más alto que ese… Los que caen antes de b se buscan.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> h(n + 1), res(q), pila;
    for (int i = 1; i <= n; i++) cin >> h[i];
    vector<vector<pair<int, int>>> desde(n + 1);
    for (int k = 0; k < q; k++) {
        int a, b;
        cin >> a >> b;
        desde[a].push_back({b, k});
    }
    for (int i = n; i >= 1; i--) {
        while (!pila.empty() && h[pila.back()] <= h[i]) pila.pop_back();
        pila.push_back(i);                      // de abajo arriba: posiciones cada vez menores
        for (auto [b, k] : desde[i]) {
            auto it = lower_bound(pila.begin(), pila.end(), b, greater<int>());
            res[k] = pila.end() - it;
        }
    }
    for (int x : res) cout << x << "\n";
}
