/* ---
titulo: El XOR más grande de un subconjunto
problema: https://cses.fi/problemset/task/3191
original: Maximum Xor Subset
tema: bits
nivel: 3
autor: ejemplo
vistas:
  base: lista  # 1d list
entrada: |
  4
  9 5 12 6
salida: |
  15
--- */
// Base: para cada bit, un número cuyo bit más alto es ese. Con ellos se forman todos los XOR posibles.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> base(30);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        for (int b = 29; b >= 0 && x > 0; b--) {
            if (!(x >> b & 1)) continue;
            if (base[b] == 0) base[b] = x;
            x ^= base[b];                   // le quita ese bit; si acaba en 0, ya se podía formar
        }
    }
    int mejor = 0;
    for (int b = 29; b >= 0; b--) mejor = max(mejor, mejor ^ base[b]);
    cout << mejor << "\n";
}
