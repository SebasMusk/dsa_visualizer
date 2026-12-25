/* ---
titulo: Ventana que se desliza: el xor
problema: https://cses.fi/problemset/task/3426
original: Sliding Window Xor
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d list
entrada: |
  8 3
  5 3 4 17
salida: |
  28
--- */
// El xor se deshace con el mismo número: hacerlo dos veces es como no hacerlo. Así que entra uno y sale otro con la misma operación.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    long long x, a, b, c;
    cin >> n >> k >> x >> a >> b >> c;
    vector<int> v(n);
    int ventana = 0, res = 0;
    for (int i = 0; i < n; i++) {
        v[i] = x;
        ventana ^= v[i];
        if (i >= k) ventana ^= v[i - k];
        if (i >= k - 1) res ^= ventana;
        x = (a * x + b) % c;
    }
    cout << res << "\n";
}
