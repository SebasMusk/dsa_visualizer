/* ---
titulo: Potencia rápida
problema: https://cses.fi/problemset/task/1095
original: Exponentiation
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  2
  3 13
  2 40
salida: |
  1594323
  511620083
--- */
// a^b mirando b en binario: se eleva al cuadrado en cada bit y se multiplica donde hay un 1.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long potencia(long long a, long long b) {
    long long r = 1;
    while (b > 0) {
        if (b & 1) r = r * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return r;
}

int main() {
    int q;
    cin >> q;
    while (q--) {
        long long a, b;
        cin >> a >> b;
        cout << potencia(a, b) << "\n";
    }
}
