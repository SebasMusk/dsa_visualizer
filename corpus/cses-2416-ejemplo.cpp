/* ---
titulo: Lo que cuesta que un tramo no baje
problema: https://cses.fi/problemset/task/2416
original: Increasing Array Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list
  pre: lista  # 1d list
  coste: lista  # 1d list
  desde: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
  res: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  6 3
  2 1 5 3 4 6
  1 6
  2 4
  4 5
salida: |
  4
  2
  0
--- */
// En [a, b] cada elemento sube hasta el mayor de los que lleva delante. Mirando los principios de derecha a izquierda, el
// elemento a manda hasta el siguiente mayor que él, y desde ahí todo es como si se empezara en ese: se suma por saltos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<long long> x(n + 2), pre(n + 2), coste(n + 2);
    for (int i = 1; i <= n; i++) {
        cin >> x[i];
        pre[i] = pre[i - 1] + x[i];
    }
    vector<vector<pair<int, int>>> desde(n + 2);
    for (int k = 0; k < q; k++) {
        int a, b;
        cin >> a >> b;
        desde[a].push_back({b, k});
    }
    vector<long long> res(q);
    vector<int> pila = {n + 1};                 // el siguiente mayor, el siguiente mayor que ese…
    for (int i = n; i >= 1; i--) {
        while (pila.size() > 1 && x[pila.back()] <= x[i]) pila.pop_back();
        int j = pila.back();
        coste[i] = coste[j] + x[i] * (j - i) - (pre[j - 1] - pre[i - 1]);     // lo que cuesta desde i hasta el final
        pila.push_back(i);
        for (auto [b, k] : desde[i]) {
            int m = *lower_bound(pila.begin(), pila.end(), b, greater<int>());      // el último que manda antes de b
            res[k] = coste[i] - coste[m] + x[m] * (b - m + 1) - (pre[b] - pre[m - 1]);
        }
    }
    for (long long v : res) cout << v << "\n";
}
