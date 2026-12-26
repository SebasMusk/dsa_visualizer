/* ---
titulo: La punta de una pirámide de xor
problema: https://cses.fi/problemset/task/2419
original: Xor Pyramid Peak
tema: bits
nivel: 2
autor: ejemplo
vistas:
entrada: |
  6
  3 7 1 4 9 2
salida: |
  15
--- */
// El de la posición i llega a la punta por tantos caminos como dice el número combinatorio C(n-1, i). Si
// son pares se anula. Y es impar justo cuando los bits de i están todos en n - 1 (Lucas).
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    int punta = 0;
    for (int i = 0; i < n; i++) {
        int v;
        cin >> v;
        if ((i & (n - 1)) == i) punta ^= v;
    }
    cout << punta << "\n";
}
