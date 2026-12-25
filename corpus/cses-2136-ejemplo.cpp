/* ---
titulo: Las dos cadenas de bits más parecidas
problema: https://cses.fi/problemset/task/2136
original: Hamming Distance
tema: bits
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  s: texto  # str texto
entrada: |
  4 6
  110111
  001000
  100001
  101000
salida: |
  1
--- */
// El XOR de dos números tiene un 1 donde son distintos: basta con contar sus unos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<unsigned> a(n);
    for (auto& x : a) {
        string s;
        cin >> s;
        for (char c : s) x = x << 1 | (c - '0');
    }
    int menos = k;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++) {
            unsigned distintos = a[i] ^ a[j];
            menos = min(menos, __builtin_popcount(distintos));
        }
    cout << menos << "\n";
}
