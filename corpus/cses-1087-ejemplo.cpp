/* ---
titulo: La cadena más corta que no aparece
problema: https://cses.fi/problemset/task/1087
original: Shortest Subsequence
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  vistas: lista  # 1d crece no_enteros set
entrada: |
  ACCTGATTCGA
salida: |
  GGC
--- */
// Se espera a que salgan las cuatro letras: la última en salir es la que obliga a llegar más lejos. Se apunta esa y se empieza de cero. Al final, una de las que falten.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s, res;
    cin >> s;
    set<char> vistas;
    for (char c : s) {
        vistas.insert(c);
        if (vistas.size() == 4) {
            res += c;
            vistas.clear();
        }
    }
    for (char c : string("ACGT"))
        if (!vistas.count(c)) {
            res += c;
            break;
        }
    cout << res << "\n";
}
