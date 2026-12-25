/* ---
titulo: KMP
problema: https://cses.fi/problemset/task/1753
original: String Matching
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  pi: lista  # 1d list
entrada: |
  abacabadabacaba
  aba
salida: |
  4
--- */
// pi[i]: cuántas letras del principio coinciden con las que acaban en i. Al fallar una no se empieza de cero: se prueba con el siguiente trozo más corto que también es
// principio. Pegando patrón, # y texto, el patrón está donde pi vale su largo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string t, p;
    cin >> t >> p;
    string s = p + "#" + t;
    vector<int> pi(s.size());
    int veces = 0;
    for (int i = 1; i < (int)s.size(); i++) {
        int j = pi[i - 1];
        while (j && s[i] != s[j]) j = pi[j - 1];
        if (s[i] == s[j]) j++;
        pi[i] = j;
        if (j == (int)p.size()) veces++;
    }
    cout << veces << "\n";
}
