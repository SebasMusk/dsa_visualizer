/* ---
titulo: Vecinos iguales en cada tramo
problema: https://codeforces.com/problemset/problem/313/B
original: Ilya and Queries
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  s: texto  # str texto
  iguales: lista  # 1d list
entrada: |
  ..##.###
  3
  1 4
  3 8
  5 6
salida: |
  2
  3
  0
--- */
// iguales[i]: cuántos de los i primeros son como el siguiente. Con eso, lo que hay entre l y r es una resta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    int m;
    cin >> s >> m;
    int n = s.size();
    vector<int> iguales(n);
    for (int i = 1; i < n; i++) iguales[i] = iguales[i - 1] + (s[i - 1] == s[i]);
    while (m--) {
        int l, r;
        cin >> l >> r;
        cout << iguales[r - 1] - iguales[l - 1] << "\n";
    }
}
