/* ---
titulo: Cuántos divisores, cuánto suman y cuánto dan multiplicados
problema: https://cses.fi/problemset/task/2182
original: Divisor Analysis
tema: numeros
nivel: 3
autor: ejemplo
vistas:
entrada: |
  2
  2 2
  3 1
salida: |
  6 28 1728
--- */
// Se va añadiendo un primo cada vez. Si había c divisores que multiplicados dan q, con p^k cada uno sale k + 1 veces, y p
// aparece 1 + 2 + … + k veces por cada uno de los c. En los exponentes se trabaja módulo MOD - 1 (Fermat).
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long potencia(long long a, long long b) {
    long long r = 1;
    for (a %= MOD; b; b /= 2) {
        if (b % 2) r = r * a % MOD;
        a = a * a % MOD;
    }
    return r;
}

int main() {
    int n;
    cin >> n;
    long long cuantos = 1, suma = 1, producto = 1;
    long long exponente = 1;                    // cuántos, pero módulo MOD - 1
    while (n--) {
        long long p, k;
        cin >> p >> k;
        cuantos = cuantos * (k + 1) % MOD;
        suma = suma * (potencia(p, k + 1) - 1 + MOD) % MOD * potencia(p - 1, MOD - 2) % MOD;
        producto = potencia(producto, k + 1) * potencia(potencia(p, k * (k + 1) / 2), exponente) % MOD;
        exponente = exponente * (k + 1) % (MOD - 1);
    }
    cout << cuantos << " " << suma << " " << producto << "\n";
}
