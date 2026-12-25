/* ---
titulo: El juego del Nim
problema: https://cses.fi/problemset/task/1730
original: Nim Game I
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  monton: lista  # 1d list
entrada: |
  2
  3
  5 7 5
  2
  4 4
salida: |
  first
  second
--- */
// Pierde quien se encuentra XOR 0: desde ahí, cualquier jugada lo estropea, y desde otro siempre hay una que lo deja a 0.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, x = 0;
        cin >> n;
        vector<int> monton(n);
        for (int& m : monton) {
            cin >> m;
            x ^= m;
        }
        cout << (x ? "first" : "second") << "\n";
    }
}
