/* ---
titulo: ¿Es primo? Miller-Rabin
tema: numeros
nivel: 3
autor: ejemplo
vistas:
entrada: |
  3
  561
  97
  1000003
salida: |
  561 NO
  97 YES
  1000003 YES
--- */
// Si n es primo, a^(n-1) = 1, y antes de llegar a 1 al hacer cuadrados solo se puede pasar por -1. Con
// estas bases no falla ningún número de menos de 3·10^9.
#include <bits/stdc++.h>
using namespace std;

long long potencia(long long a, long long b, long long m) {
    long long r = 1;
    for (a %= m; b > 0; b /= 2) {
        if (b % 2 == 1) r = (__int128)r * a % m;
        a = (__int128)a * a % m;
    }
    return r;
}

bool es_primo(long long n) {
    if (n < 2) return false;
    for (int p : {2, 3, 5, 7})
        if (n % p == 0) return n == p;
    long long d = n - 1;
    int s = 0;
    while (d % 2 == 0) {                    // n - 1 = d · 2^s
        d /= 2;
        s++;
    }
    for (int a : {2, 3, 5, 7}) {
        long long x = potencia(a, d, n);
        bool pasa = x == 1 || x == n - 1;
        for (int i = 1; i < s && !pasa; i++) {
            x = (__int128)x * x % n;
            pasa = x == n - 1;
        }
        if (!pasa) return false;
    }
    return true;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n;
        cin >> n;
        cout << n << " " << (es_primo(n) ? "YES" : "NO") << "\n";
    }
}
