/* ---
titulo: Elevar a una potencia elevada a otra
problema: https://cses.fi/problemset/task/1712
original: Exponentiation II
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  2
  3 7 1
  15 2 2
salida: |
  2187
  50625
--- */
// a^(b^c) con módulo primo: por el pequeño teorema de Fermat, el exponente se puede tomar módulo MOD - 1.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long potencia(long long a, long long b, long long m) {
    long long r = 1;
    while (b > 0) {
        if (b % 2 == 1) r = r * a % m;
        a = a * a % m;
        b /= 2;
    }
    return r;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long a, b, c;
        cin >> a >> b >> c;
        long long e = potencia(b, c, MOD - 1);
        cout << potencia(a, e, MOD) << "\n";
    }
}
