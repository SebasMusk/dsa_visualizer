/* ---
titulo: Números combinatorios con factoriales
problema: https://cses.fi/problemset/task/1079
original: Binomial Coefficients
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  piden: lista  # 2d parejas tuple_list
  fact: lista  # 1d list
  inv: lista  # 1d list
entrada: |
  3
  5 3
  8 1
  9 5
salida: |
  10
  8
  126
--- */
// C(n, k) = n! / (k! · (n-k)!). Dividir con módulo es multiplicar por el inverso, y el de n! se saca con una potencia.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long potencia(long long a, long long b) {
    long long r = 1;
    for (; b > 0; b /= 2, a = a * a % MOD)
        if (b % 2) r = r * a % MOD;
    return r;
}

int main() {
    int q, N = 0;
    cin >> q;
    vector<pair<int, int>> piden(q);
    for (auto& [n, k] : piden) {
        cin >> n >> k;
        N = max(N, n);                      // hasta qué factorial hace falta
    }
    vector<long long> fact(N + 1, 1), inv(N + 1);
    for (int i = 1; i <= N; i++) fact[i] = fact[i - 1] * i % MOD;
    inv[N] = potencia(fact[N], MOD - 2);
    for (int i = N; i > 0; i--) inv[i - 1] = inv[i] * i % MOD;
    for (auto [n, k] : piden)
        cout << fact[n] * inv[k] % MOD * inv[n - k] % MOD << "\n";
}
