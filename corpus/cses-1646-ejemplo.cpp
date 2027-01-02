/* ---
titulo: Sumas acumuladas
problema: https://cses.fi/problemset/task/1646
original: Static Range Sum Queries
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  pre: lista  # 1d cuenta list
entrada: |
  7 2
  3 1 4 1 5 9 2
  2 5
  1 7
salida: |
  11
  25
--- */
// pre[i]: lo que suman los i primeros. Un tramo es lo que hay hasta su final menos lo que hay antes de su principio: cada consulta es una resta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<long long> pre(n + 1);
    for (int i = 1; i <= n; i++) {
        cin >> pre[i];
        pre[i] += pre[i - 1];
    }
    while (q--) {
        int l, r;
        cin >> l >> r;
        cout << pre[r] - pre[l - 1] << "\n";
    }
}
