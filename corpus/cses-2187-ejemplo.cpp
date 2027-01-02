/* ---
titulo: Paréntesis que empiezan de una manera dada
problema: https://cses.fi/problemset/task/2187
original: Bracket Sequences II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  fact: lista  # 1d list
entrada: |
  8
  (()(
salida: |
  3
--- */
// Ya hay `abre` abiertos sin cerrar, y quedan k por escribir. De todas las maneras de colocar los que faltan se quitan las que
// se cierran de más en algún momento: reflejando el camino desde ahí, son tantas como otro número combinatorio.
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
    string s;
    cin >> n >> s;
    vector<long long> fact(n + 1, 1);
    for (int i = 1; i <= n; i++) fact[i] = fact[i - 1] * i % MOD;
    auto c = [&](int a, int b) { return b < 0 ? 0 : fact[a] * potencia(fact[b] * fact[a - b] % MOD, MOD - 2) % MOD; };
    int abre = 0;
    for (char x : s) {
        abre += x == '(' ? 1 : -1;
        if (abre < 0) break;
    }
    int k = n - s.size(), faltan = (k - abre) / 2;      // cuántos hay que abrir todavía
    if (n % 2 || abre < 0 || k < abre) cout << 0 << "\n";
    else cout << (c(k, faltan) - c(k, faltan - 1) + MOD) % MOD << "\n";
}
