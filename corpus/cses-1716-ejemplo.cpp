/* ---
titulo: Repartir manzanas: estrellas y barras
problema: https://cses.fi/problemset/task/1716
original: Distributing Apples
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  fact: lista  # 1d list
entrada: |
  3 4
salida: |
  15
--- */
// Repartir m manzanas entre n niños es colocar n - 1 barras entre m estrellas: C(n + m - 1, m). Son tres factoriales, y dividir con módulo es
// multiplicar por el inverso, que sale con una potencia.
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
    int n, m;
    cin >> n >> m;
    vector<long long> fact(n + m, 1);
    for (int i = 1; i < n + m; i++) fact[i] = fact[i - 1] * i % MOD;
    cout << fact[n + m - 1] * potencia(fact[m] * fact[n - 1] % MOD, MOD - 2) % MOD << "\n";
}
