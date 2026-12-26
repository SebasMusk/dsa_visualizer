/* ---
titulo: Bordes de una cadena
problema: https://cses.fi/problemset/task/1732
original: Finding Borders
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  pi: lista  # 1d list
  bordes: lista  # 1d crece list revuelve
entrada: |
  abcababcab
salida: |
  2 5
--- */
// pi[i]: el borde más largo de s[0..i], o sea, el principio que también es final. Los demás bordes son
// bordes de ese.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<int> pi(n), bordes;
    for (int i = 1; i < n; i++) {
        int k = pi[i - 1];
        while (k > 0 && s[i] != s[k]) k = pi[k - 1];
        if (s[i] == s[k]) k++;
        pi[i] = k;
    }
    for (int k = pi[n - 1]; k > 0; k = pi[k - 1]) bordes.push_back(k);
    reverse(bordes.begin(), bordes.end());
    for (int k : bordes) cout << k << " ";
    cout << "\n";
}
