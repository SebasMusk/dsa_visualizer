/* ---
titulo: El palíndromo más largo que acaba en cada letra
problema: https://cses.fi/problemset/task/3138
original: All Palindromes
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  t: texto  # str texto
  r: lista  # 1d cuenta list
entrada: |
  abbabaa
salida: |
  1 1 2 4 3 3 2
--- */
// Manacher dice hasta dónde llega el palíndromo de cada centro. El más largo que acaba en j es el del primer centro que llega
// hasta j, y al pasar a la letra siguiente ese centro solo puede ir hacia delante.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s, t = "|";
    cin >> s;
    for (char c : s) {
        t += c;
        t += '|';                               // así los de largo par también tienen un centro
    }
    int n = t.size();
    vector<int> r(n);
    for (int i = 0, centro = 0; i < n; i++) {
        int fin = centro + r[centro];
        if (i < fin) r[i] = min(fin - i, r[2 * centro - i]);
        while (i - r[i] > 0 && i + r[i] + 1 < n && t[i - r[i] - 1] == t[i + r[i] + 1]) r[i]++;
        if (i + r[i] > fin) centro = i;
    }
    int c = 0;
    for (int j = 1; j < n; j += 2) {
        while (c + r[c] < j) c++;
        cout << j + 1 - c << " ";
    }
    cout << "\n";
}
