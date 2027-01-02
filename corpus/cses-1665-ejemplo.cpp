/* ---
titulo: Repartir en equipos sin demasiada diferencia
problema: https://cses.fi/problemset/task/1665
original: Coding Company
tema: dp
nivel: 3
autor: ejemplo
vistas:
  t: lista  # 1d list ordena
  dp: rejilla  # 2d dos_indices list recorre_fila
  sig: rejilla  # 2d dos_indices list seguidos
entrada: |
  4 3
  5 2 4 3
salida: |
  13
--- */
// Ordenados, un equipo se abre con el más flojo y se cierra con el más fuerte. Se cuenta por cuántos equipos hay abiertos y cuánta diferencia llevan: al pasar de uno al siguiente, cada
// equipo abierto suma lo que se llevan los dos.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> t(n);
    for (auto& v : t) cin >> v;
    sort(t.begin(), t.end());
    vector<vector<long long>> dp(n + 2, vector<long long>(x + 1));      // dp[abiertos][diferencia]
    dp[0][0] = 1;
    for (int i = 0; i < n; i++) {
        int d = i > 0 ? t[i] - t[i - 1] : 0;
        vector<vector<long long>> sig(n + 2, vector<long long>(x + 1));
        for (int k = 0; k <= i; k++)
            for (int s = 0; s + k * d <= x; s++) {
                long long f = dp[k][s];
                int suma = s + k * d;
                sig[k][suma] = (sig[k][suma] + f * (k + 1)) % MOD;      // solo, o a uno que ya está abierto
                sig[k + 1][suma] = (sig[k + 1][suma] + f) % MOD;        // abre uno
                if (k > 0) sig[k - 1][suma] = (sig[k - 1][suma] + f * k) % MOD;       // cierra uno
            }
        dp = sig;
    }
    long long total = 0;
    for (long long f : dp[0]) total += f;
    cout << total % MOD << "\n";
}
