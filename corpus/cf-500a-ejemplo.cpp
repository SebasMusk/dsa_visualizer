/* ---
titulo: Portales que solo van hacia delante
problema: https://codeforces.com/problemset/problem/500/A
original: New Year Transportation
tema: dirigidos
nivel: 1
autor: ejemplo
vistas:
  salta: lista  # 1d list
entrada: |
  9 7
  2 3 1 2 3 1 1 1
salida: |
  YES
--- */
// De cada celda sale un solo portal, y siempre hacia delante: se salta de uno en otro hasta llegar a la que se busca o pasarse.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, meta;
    cin >> n >> meta;
    vector<int> salta(n + 1);
    for (int i = 1; i < n; i++) cin >> salta[i];
    int i = 1;
    while (i < meta) i += salta[i];
    cout << (i == meta ? "YES" : "NO") << "\n";
}
