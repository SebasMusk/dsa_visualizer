/* ---
titulo: XOR de un tramo
problema: https://cses.fi/problemset/task/1650
original: Range Xor Queries
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  pre: lista  # 1d list
entrada: |
  8 3
  3 2 4 5 1 1 5 3
  2 4
  5 6
  1 8
salida: |
  3
  0
  6
--- */
// El XOR se deshace a sí mismo: el de a…b es el de los b primeros con el de los a - 1 primeros.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> pre(n + 1);
    for (int i = 1; i <= n; i++) {
        int x;
        cin >> x;
        pre[i] = pre[i - 1] ^ x;
    }
    while (q--) {
        int a, b;
        cin >> a >> b;
        cout << (pre[b] ^ pre[a - 1]) << "\n";
    }
}
