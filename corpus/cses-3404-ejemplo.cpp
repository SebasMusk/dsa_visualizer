/* ---
titulo: La subsecuencia común más larga de dos permutaciones
problema: https://cses.fi/problemset/task/3404
original: Permutation Subsequence
tema: dp
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  sitio: lista  # 1d list
  previo: lista  # 1d list salta
  fin: lista  # 1d crece list
  res: lista  # 1d crece list revuelve
entrada: |
  7 5
  4 1 6 2 7 3 5
  1 4 2 3 5
salida: |
  4
  1 2 3 5
--- */
// Se cambia cada número de la primera por el sitio que ocupa en la segunda. Una subsecuencia común es entonces una creciente, y la más larga se saca con búsquedas binarias.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> a(n), sitio(max(n, m) + 1, -1), previo(n, -1), fin;
    for (auto& x : a) cin >> x;
    for (int j = 0; j < m; j++) {
        int x;
        cin >> x;
        sitio[x] = j;
    }
    auto antes = [&](int i, int j) { return sitio[a[i]] < sitio[a[j]]; };
    for (int i = 0; i < n; i++) {
        if (sitio[a[i]] < 0) continue;                  // no está en la segunda
        int k = lower_bound(fin.begin(), fin.end(), i, antes) - fin.begin();
        if (k > 0) previo[i] = fin[k - 1];
        if (k == (int)fin.size()) fin.push_back(i);
        else fin[k] = i;                                // fin[k]: dónde acaba la mejor de k + 1
    }
    vector<int> res;
    for (int i = fin.back(); i >= 0; i = previo[i]) res.push_back(a[i]);
    reverse(res.begin(), res.end());
    cout << res.size() << "\n";
    for (int x : res) cout << x << " ";
    cout << "\n";
}
