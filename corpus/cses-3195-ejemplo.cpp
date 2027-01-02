/* ---
titulo: Una fila cualquiera de una pirámide de xor
problema: https://cses.fi/problemset/task/3195
original: Xor Pyramid Row
tema: bits
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d list
entrada: |
  6 3
  3 7 1 4 9 2
salida: |
  1 11 14
--- */
// Subir una fila es v[i] ^ v[i+1]. Subir dos es v[i] ^ v[i+2], porque el de en medio sale dos veces; cuatro, v[i] ^ v[i+4]. Así que cualquier altura se
// sube en saltos de potencias de dos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    int faltan = n - k;
    for (int salto = 1; salto <= faltan; salto *= 2) {
        if (!(faltan & salto)) continue;
        for (int i = 0; i + salto < (int)v.size(); i++) v[i] ^= v[i + salto];
        v.resize(v.size() - salto);
    }
    for (int x : v) cout << x << " ";
    cout << "\n";
}
