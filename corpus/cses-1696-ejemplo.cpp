/* ---
titulo: Parejas de baile: Kuhn
problema: https://cses.fi/problemset/task/1696
original: School Dance
tema: flujos
nivel: 2
autor: ejemplo
vistas:
  gusta: bipartito  # 2d_desigual bipartito fila_crece list recorre_fila
  pareja: lista  # 1d list
  vista: lista  # 1d list no_enteros
entrada: |
  4 4 7
  1 1
  1 2
  2 1
  3 1
  3 3
  4 3
  4 4
salida: |
  4
  2 1
  1 2
  3 3
  4 4
--- */
// Cada chico busca pareja. Si la que le gusta ya está cogida, se intenta que su pareja de ahora encuentre a otra.
#include <bits/stdc++.h>
using namespace std;

int n, m, k;
vector<vector<int>> gusta;
vector<int> pareja;                         // pareja[b]: con quién baila b
vector<bool> vista;

bool busca(int a) {
    for (int b : gusta[a]) {
        if (vista[b]) continue;
        vista[b] = true;
        if (pareja[b] == 0 || busca(pareja[b])) {
            pareja[b] = a;
            return true;
        }
    }
    return false;
}

int main() {
    cin >> n >> m >> k;
    gusta.resize(n + 1);
    pareja.resize(m + 1);
    while (k--) {
        int a, b;
        cin >> a >> b;
        gusta[a].push_back(b);
    }
    int cuantas = 0;
    for (int a = 1; a <= n; a++) {
        vista.assign(m + 1, false);
        if (busca(a)) cuantas++;
    }
    cout << cuantas << "\n";
    for (int b = 1; b <= m; b++)
        if (pareja[b]) cout << pareja[b] << " " << b << "\n";
}
