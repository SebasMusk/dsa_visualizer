/* ---
titulo: El palíndromo más largo: Manacher
problema: https://cses.fi/problemset/task/1111
original: Longest Palindrome
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  t: texto  # str texto
  radio: lista  # 1d cuenta list
entrada: |
  aybabtu
salida: |
  bab
--- */
// Con un # entre cada dos letras, todos los palíndromos tienen centro. radio[i] se copia de su espejo
// respecto al palíndromo que llega más lejos, y solo se compara lo que se sale de él.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s, t = "#";
    cin >> s;
    for (char c : s) {
        t += c;
        t += '#';
    }
    int n = t.size(), centro = 0, mejor = 0;
    vector<int> radio(n);
    for (int i = 0; i < n; i++) {
        int fin = centro + radio[centro];
        if (i < fin) radio[i] = min(fin - i, radio[2 * centro - i]);
        while (i - radio[i] - 1 >= 0 && i + radio[i] + 1 < n && t[i - radio[i] - 1] == t[i + radio[i] + 1]) radio[i]++;
        if (i + radio[i] > fin) centro = i;
        if (radio[i] > radio[mejor]) mejor = i;
    }
    cout << s.substr((mejor - radio[mejor]) / 2, radio[mejor]) << "\n";
}
