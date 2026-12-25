/* ---
titulo: Las dos funciones de una cadena: Z y π
problema: https://cses.fi/problemset/task/2107
original: String Functions
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  z: lista  # 1d cuenta list
  p: lista  # 1d list
entrada: |
  aabaaab
salida: |
  0 1 0 2 3 1 0
  0 1 0 1 2 2 3
--- */
// z[i] es cuánto se parece al principio lo que empieza en i. p[i], cuánto de lo que acaba en i es también un principio. Las dos salen de
// una pasada, aprovechando lo que ya se sabe de las anteriores.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<int> z(n), p(n);
    for (int i = 1, l = 0, r = 0; i < n; i++) {
        if (i < r) z[i] = min(r - i, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) l = i, r = i + z[i];
    }
    for (int i = 1; i < n; i++) {
        int k = p[i - 1];
        while (k && s[i] != s[k]) k = p[k - 1];
        if (s[i] == s[k]) k++;
        p[i] = k;
    }
    for (int x : z) cout << x << " ";
    cout << "\n";
    for (int x : p) cout << x << " ";
    cout << "\n";
}
