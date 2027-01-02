/* ---
titulo: Números casi de la suerte
problema: https://codeforces.com/problemset/problem/110/A
original: Nearly Lucky Number
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  n: texto  # str texto
entrada: |
  4070744
salida: |
  NO
--- */
// Primero se cuentan las cifras que son un 4 o un 7. Después se mira si esa cuenta se escribe también solo
// con cuatros y sietes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string n;
    cin >> n;
    int cuantas = 0;
    for (char c : n)
        if (c == '4' || c == '7') cuantas++;
    bool bien = true;
    for (char c : to_string(cuantas))
        if (c != '4' && c != '7') bien = false;
    cout << (bien ? "YES" : "NO") << "\n";
}
