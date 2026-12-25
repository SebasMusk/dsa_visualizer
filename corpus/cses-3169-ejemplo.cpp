/* ---
titulo: Listas en las que cada dos seguidos tienen el mismo mínimo común múltiplo
problema: https://cses.fi/problemset/task/3169
original: Counting LCM Arrays
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  res: rejilla  # 2d dos_indices list parejas
  paso: rejilla  # 2d dos_indices list parejas
  c: rejilla  # 2d dos_indices list parejas
entrada: |
  2
  5 12
  9 7
salida: |
  559
  89
--- */
// Cada primo de k va por su cuenta. Si está elevado a e, de cada dos vecinos uno lleva la potencia entera: o el último la lleva, o lleva una de las e más pequeñas y el anterior sí la
// lleva. Queda f(n) = f(n-1) + e·f(n-2), y con potencias de matrices se llega a n en pocos pasos.
#include <bits/stdc++.h>
using namespace std;

typedef array<array<long long, 2>, 2> Matriz;
const int MOD = 1e9 + 7;

Matriz por(const Matriz& a, const Matriz& b) {
    Matriz c{};
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 2; j++)
            for (int k = 0; k < 2; k++) c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
    return c;
}

long long listas(long long n, int e) {
    Matriz res = {{{1, 0}, {0, 1}}}, paso = {{{1, e}, {1, 0}}};
    for (n--; n; n /= 2) {
        if (n % 2) res = por(res, paso);
        paso = por(paso, paso);
    }
    return (res[0][0] * (e + 1) + res[0][1]) % MOD;     // f(1) = e + 1, f(0) = 1
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n, k, res = 1;
        cin >> n >> k;
        for (long long p = 2; p * p <= k; p++) {
            int e = 0;
            while (k % p == 0) {
                k /= p;
                e++;
            }
            if (e) res = res * listas(n, e) % MOD;
        }
        if (k > 1) res = res * listas(n, 1) % MOD;
        cout << res << "\n";
    }
}
