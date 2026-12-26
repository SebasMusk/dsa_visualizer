/* ---
titulo: Caminos en un tablero enorme con pocas trampas
problema: https://cses.fi/problemset/task/1078
original: Grid Paths II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  fact: lista  # 1d list
  inv: lista  # 1d list
  trampas: lista  # 2d crece ordena parejas tuple_list
  libres: lista  # 1d list
entrada: |
  4 2
  2 3
  3 2
salida: |
  2
--- */
// Sin trampas, los caminos son un número combinatorio. libres[i]: los que llegan a la trampa i sin pisar otra. Son todos los que llegan, menos los que pisan antes alguna: se
// reparten según cuál es la primera. La meta es una trampa más.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;
vector<long long> fact, inv;                    // los factoriales y sus inversos

long long potencia(long long a, long long b) {
    long long r = 1;
    for (; b; b /= 2, a = a * a % MOD) if (b % 2) r = r * a % MOD;
    return r;
}

long long caminos(pair<int, int> a, pair<int, int> b) {
    int baja = b.first - a.first, der = b.second - a.second;
    if (baja < 0 || der < 0) return 0;
    return fact[baja + der] * inv[baja] % MOD * inv[der] % MOD;
}

int main() {
    int n, m;
    cin >> n >> m;
    fact.assign(2 * n, 1);
    inv.resize(2 * n);
    for (int i = 1; i < 2 * n; i++) fact[i] = fact[i - 1] * i % MOD;
    inv[2 * n - 1] = potencia(fact[2 * n - 1], MOD - 2);
    for (int i = 2 * n - 1; i > 0; i--) inv[i - 1] = inv[i] * i % MOD;
    vector<pair<int, int>> trampas(m);
    for (auto& [y, x] : trampas) cin >> y >> x;
    trampas.push_back({n, n});
    sort(trampas.begin(), trampas.end());
    vector<long long> libres(m + 1);
    for (int i = 0; i <= m; i++) {
        libres[i] = caminos({1, 1}, trampas[i]);
        for (int j = 0; j < i; j++) libres[i] = (libres[i] + MOD - libres[j] * caminos(trampas[j], trampas[i]) % MOD) % MOD;
    }
    cout << libres[m] << "\n";
}
