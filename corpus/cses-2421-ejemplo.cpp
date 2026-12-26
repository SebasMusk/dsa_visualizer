/* ---
titulo: Reordenar letras sin dos iguales seguidas
problema: https://cses.fi/problemset/task/2421
original: Counting Reorders
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  fact: lista  # 1d list
  inv: lista  # 1d list
  veces: mapa  # cuenta map mapa
  dp: lista  # 1d list
  nuevo: lista  # 1d list
entrada: |
  aabbc
salida: |
  12
--- */
// Las c copias de una letra se pegan en j bloques: hay C(c-1, j-1) maneras de cortarlas. Se mezclan los
// bloques de todas las letras. Donde dos bloques de la misma letra quedan juntos se ha contado de más:
// sumando y restando según los pegados que haya, solo quedan las buenas.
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
    string s;
    cin >> s;
    int n = s.size();
    vector<long long> fact(n + 1, 1), inv(n + 1, 1);
    for (int i = 1; i <= n; i++) {
        fact[i] = fact[i - 1] * i % MOD;
        inv[i] = potencia(fact[i], MOD - 2);
    }
    map<char, int> veces;
    for (char letra : s) veces[letra]++;
    vector<long long> dp = {1};         // dp[b]: con b bloques ya mezclados, y dividido entre b!, que sale de los números combinatorios de mezclarlos
    for (auto [letra, c] : veces) {
        vector<long long> nuevo(dp.size() + c);
        for (int j = 1; j <= c; j++) {
            long long cortes = fact[c - 1] * inv[j - 1] % MOD * inv[c - j] % MOD * inv[j] % MOD;
            for (int b = 0; b < (int)dp.size(); b++) nuevo[b + j] = (nuevo[b + j] + dp[b] * cortes) % MOD;
        }
        dp = nuevo;
    }
    long long total = 0;
    for (int b = 0; b <= n; b++) {
        long long estos = dp[b] * fact[b] % MOD;
        total = (total + ((n - b) % 2 == 0 ? estos : MOD - estos)) % MOD;
    }
    cout << total << "\n";
}
