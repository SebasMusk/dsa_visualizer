/* ---
titulo: Cuántos paréntesis correctos: Catalan
problema: https://cses.fi/problemset/task/2064
original: Bracket Sequences I
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  fact: lista  # 1d list seguidos
entrada: |
  10
salida: |
  42
--- */
// De todas las maneras de colocar m «(» y m «)», vale una de cada m + 1: los números de Catalan, (2m)! /
// (m! · (m + 1)!). Dividir con módulo es multiplicar por el inverso, que sale con una potencia.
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
    int n;
    cin >> n;
    vector<long long> fact(n + 2, 1);
    for (int i = 2; i <= n + 1; i++) fact[i] = fact[i - 1] * i % MOD;
    int m = n / 2;
    if (n % 2) cout << 0 << "\n";
    else cout << fact[n] * potencia(fact[m] * fact[m + 1] % MOD, MOD - 2) % MOD << "\n";
}
