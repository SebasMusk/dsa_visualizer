/* ---
titulo: Una clave que contiene todas: De Bruijn
problema: https://cses.fi/problemset/task/1692
original: De Bruijn Sequence
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  usadas: lista  # crece set textos
entrada: |
  3
salida: |
  0011101000
--- */
// Cada nodo son los n - 1 últimos bits y cada arista añade uno. Un circuito de Euler pasa por todas las
// claves una vez.
#include <bits/stdc++.h>
using namespace std;

int n;
set<string> usadas;
string bits;

void dfs(string nodo) {
    for (char b : {'0', '1'}) {
        string clave = nodo + b;
        if (usadas.count(clave)) continue;
        usadas.insert(clave);
        dfs(clave.substr(1));
        bits += b;
    }
}

int main() {
    cin >> n;
    string ceros(n - 1, '0');
    dfs(ceros);
    cout << bits + ceros << "\n";
}
