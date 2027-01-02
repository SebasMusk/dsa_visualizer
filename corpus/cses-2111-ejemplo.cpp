/* ---
titulo: Multiplicar polinomios: NTT
problema: https://cses.fi/problemset/task/2111
original: Apples and Bananas
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a[]: lista  # 1d cuenta entre_si intercambia list
  b[]: lista  # 1d cuenta entre_si intercambia list
entrada: |
  3 4 3
  3 1 2 1
  2 3 3
salida: |
  0 2 5 3 2
--- */
// Se evalúan los dos polinomios en las raíces de 1, se multiplican valor a valor y se vuelve atrás.
// Es la FFT con enteros: módulo 998244353, donde 3 tiene potencias que hacen de raíces de 1.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 998244353;

long long potencia(long long a, long long b) {
    long long r = 1;
    for (; b > 0; b /= 2, a = a * a % MOD)
        if (b % 2) r = r * a % MOD;
    return r;
}

void ntt(vector<long long>& a, bool atras) {
    int n = a.size();
    for (int i = 1, j = 0; i < n; i++) {    // cada uno, a la posición de sus bits al revés
        int bit = n / 2;
        for (; j & bit; bit /= 2) j ^= bit;
        j ^= bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int largo = 2; largo <= n; largo *= 2) {
        long long w = potencia(3, (MOD - 1) / largo);
        if (atras) w = potencia(w, MOD - 2);
        for (int i = 0; i < n; i += largo) {
            long long p = 1;
            for (int k = i; k < i + largo / 2; k++) {
                long long u = a[k], v = a[k + largo / 2] * p % MOD;
                a[k] = (u + v) % MOD;
                a[k + largo / 2] = (u - v + MOD) % MOD;
                p = p * w % MOD;
            }
        }
    }
    if (atras) {
        long long inv = potencia(n, MOD - 2);
        for (auto& x : a) x = x * inv % MOD;
    }
}

int main() {
    int k, n, m;
    cin >> k >> n >> m;
    int tam = 1;
    while (tam <= 2 * k) tam *= 2;
    vector<long long> a(tam), b(tam);       // a[w]: cuántas manzanas pesan w
    for (int i = 0, x; i < n; i++) cin >> x, a[x]++;
    for (int i = 0, x; i < m; i++) cin >> x, b[x]++;
    ntt(a, false);
    ntt(b, false);
    for (int i = 0; i < tam; i++) a[i] = a[i] * b[i] % MOD;
    ntt(a, true);
    for (int w = 2; w <= 2 * k; w++) cout << a[w] << " ";
    cout << "\n";
}
