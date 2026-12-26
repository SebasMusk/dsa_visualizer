/* ---
titulo: Reordenar una suma
problema: https://codeforces.com/problemset/problem/339/A
original: Helpful Maths
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  s: texto  # str texto
  suma: lista  # 1d crece list no_enteros ordena
entrada: |
  3+2+1+3+1+2
salida: |
  1+1+2+2+3+3
--- */
// De memoria se suma mejor de menor a mayor: se separan los números, se ordenan y se vuelven a unir.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    vector<char> suma;
    for (char c : s)
        if (c != '+') suma.push_back(c);
    sort(suma.begin(), suma.end());
    for (int i = 0; i < (int)suma.size(); i++) {
        if (i > 0) cout << "+";
        cout << suma[i];
    }
    cout << "\n";
}
