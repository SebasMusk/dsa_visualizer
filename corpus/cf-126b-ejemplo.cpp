/* ---
titulo: Lo que está al principio, en medio y al final
problema: https://codeforces.com/problemset/problem/126/B
original: Password
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  pi: lista  # 1d list
entrada: |
  abaxabayaba
salida: |
  aba
--- */
// La función prefijo dice, para cada sitio, el comienzo más largo que acaba ahí. El del último es el mejor candidato: vale si en algún sitio de antes se llega a tanto, y si no, el
// siguiente que también es principio y final.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size(), medio = 0;
    vector<int> pi(n);
    for (int i = 1; i < n; i++) {
        int k = pi[i - 1];
        while (k > 0 && s[i] != s[k]) k = pi[k - 1];
        if (s[i] == s[k]) k++;
        pi[i] = k;
        if (i < n - 1) medio = max(medio, k);
    }
    int k = pi[n - 1];
    if (k > medio) k = pi[k - 1];
    if (k > 0) cout << s.substr(0, k) << "\n";
    else cout << "Just a legend\n";
}
