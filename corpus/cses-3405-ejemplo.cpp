/* ---
titulo: Ventana que se desliza: el or
problema: https://cses.fi/problemset/task/3405
original: Sliding Window Or
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d list
  desde: lista  # 1d list
  hasta: lista  # 1d list seguidos
entrada: |
  8 3
  5 3 4 17
salida: |
  29
--- */
// Un or no se puede deshacer. Se parte la lista en bloques de k: una ventana es el final de un bloque y el principio del siguiente. Con lo que
// se lleva desde el principio de cada bloque, y lo que queda hasta su final, sale cualquiera.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    long long x, a, b, c;
    cin >> n >> k >> x >> a >> b >> c;
    vector<int> v(n), desde(n), hasta(n);
    for (int i = 0; i < n; i++) {
        v[i] = x;
        x = (a * x + b) % c;
    }
    for (int i = 0; i < n; i++) desde[i] = i % k ? desde[i - 1] | v[i] : v[i];
    for (int i = n - 1; i >= 0; i--) hasta[i] = (i + 1) % k && i + 1 < n ? hasta[i + 1] | v[i] : v[i];
    int res = 0;
    for (int i = 0; i + k <= n; i++) res ^= hasta[i] | desde[i + k - 1];
    cout << res << "\n";
}
