/* ---
titulo: La suma de los divisores de todos hasta n
problema: https://cses.fi/problemset/task/1082
original: Sum of Divisors
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  20
salida: |
  339
--- */
// El divisor d está en n/d números, así que aporta d · (n/d). Y n/d vale lo mismo en tramos enteros de d: se suma cada tramo
// de golpe, y no hay más de 2·√n.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long suma(long long a, long long b) {      // a + (a+1) + … + b
    long long k = b - a + 1, s = a + b;
    if (k % 2 == 0) k /= 2;
    else s /= 2;
    return (k % MOD) * (s % MOD) % MOD;
}

int main() {
    long long n, total = 0;
    cin >> n;
    for (long long d = 1, hasta; d <= n; d = hasta + 1) {
        long long veces = n / d;
        hasta = n / veces;                      // el último d que da el mismo cociente
        total = (total + suma(d, hasta) * (veces % MOD)) % MOD;
    }
    cout << total << "\n";
}
