/* ---
titulo: Nim quitando como mucho tres
problema: https://cses.fi/problemset/task/1098
original: Nim Game II
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  grundy: lista  # 1d list
entrada: |
  2
  3
  5 7 5
  2
  4 8
salida: |
  first
  second
--- */
// Si solo se pueden quitar 1, 2 o 3, de cada montón importa su resto al dividir por 4: es el valor de
// Grundy.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, x = 0;
        cin >> n;
        vector<int> grundy(n);
        for (int& g : grundy) {
            int m;
            cin >> m;
            g = m % 4;
            x ^= g;
        }
        cout << (x ? "first" : "second") << "\n";
    }
}
