/* ---
titulo: Código Gray
problema: https://cses.fi/problemset/task/2205
original: Gray Code
tema: bits
nivel: 1
autor: ejemplo
vistas:
entrada: |
  3
salida: |
  000
  001
  011
  010
  110
  111
  101
  100
--- */
// i ^ (i >> 1): al pasar de i a i + 1 solo cambia un bit.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    for (int i = 0; i < 1 << n; i++) {
        int g = i ^ (i >> 1);
        for (int b = n - 1; b >= 0; b--) cout << (g >> b & 1);
        cout << "\n";
    }
}
