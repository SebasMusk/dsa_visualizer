/* ---
titulo: Reordenar para que sea palíndromo
problema: https://cses.fi/problemset/task/1755
original: Palindrome Reorder
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  cnt: lista  # 1d cuenta list
entrada: |
  DACABACB
salida: |
  NO SOLUTION
--- */
// Cada letra pone la mitad de sus copias a cada lado; solo una puede ser impar, y va en el centro.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int cnt[26] = {};
    for (char c : s) cnt[c - 'A']++;
    string mitad, centro;
    for (int k = 0; k < 26; k++) {
        if (cnt[k] % 2 == 1) centro += char('A' + k);
        mitad += string(cnt[k] / 2, 'A' + k);
    }
    if (centro.size() > 1) {
        cout << "NO SOLUTION\n";
        return 0;
    }
    string vuelta(mitad.rbegin(), mitad.rend());
    cout << mitad + centro + vuelta << "\n";
}
