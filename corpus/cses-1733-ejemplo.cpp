/* ---
titulo: Periodos de una cadena
problema: https://cses.fi/problemset/task/1733
original: Finding Periods
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  z: lista  # 1d cuenta list
entrada: |
  abcabca
salida: |
  3 6 7
--- */
// Con la función Z: p es un periodo si lo que hay desde p coincide con el principio hasta el final.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<int> z(n);
    for (int i = 1, l = 0, r = 0; i < n; i++) {
        if (i < r) z[i] = min(r - i, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) l = i, r = i + z[i];
    }
    for (int p = 1; p <= n; p++)
        if (p == n || p + z[p] == n) cout << p << " ";
    cout << "\n";
}
