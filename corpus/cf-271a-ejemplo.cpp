/* ---
titulo: El próximo año con todas las cifras distintas
problema: https://codeforces.com/problemset/problem/271/A
original: Beautiful Year
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  cifras: lista  # 1d no_enteros set
entrada: |
  2008
salida: |
  2013
--- */
// Se va año a año. Un set se queda con las cifras sin repetir: si son cuatro, ya está.
#include <bits/stdc++.h>
using namespace std;

set<char> cifras_de(int y) {
    string s = to_string(y);
    return set<char>(s.begin(), s.end());
}

int main() {
    int y;
    cin >> y;
    y++;
    set<char> cifras = cifras_de(y);
    while (cifras.size() < 4) {
        y++;
        cifras = cifras_de(y);
    }
    cout << y << "\n";
}
