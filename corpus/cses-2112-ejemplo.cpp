/* ---
titulo: Distancias entre unos: multiplicar polinomios con una NTT
problema: https://cses.fi/problemset/task/2112
original: One Bit Positions
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  a[]: lista  # 1d entre_si intercambia list
  b[]: lista  # 1d entre_si intercambia list
entrada: |
  1101
salida: |
  1 1 1
--- */
// Si se multiplica el polinomio de los unos por el mismo dado la vuelta, en el grado n - 1 + k se juntan las parejas que están a distancia k. La NTT
// es una FFT con enteros módulo un primo: evalúa los dos en las raíces de la unidad, se multiplica punto a punto y se deshace.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 998244353, G = 3;

long long potencia(long long a, long long b) {
    long long r = 1;
    for (; b; b /= 2, a = a * a % MOD) if (b % 2) r = r * a % MOD;
    return r;
}

void ntt(vector<long long>& a, bool alreves) {
    int n = a.size();
    for (int i = 1, j = 0; i < n; i++) {        // cada uno, al sitio que tienen sus bits dados la vuelta
        int bit = n / 2;
        for (; j & bit; bit /= 2) j -= bit;
        j += bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int largo = 2; largo <= n; largo *= 2) {
        long long raiz = potencia(G, (MOD - 1) / largo);
        if (alreves) raiz = potencia(raiz, MOD - 2);
        for (int i = 0; i < n; i += largo) {
            long long w = 1;
            for (int k = i; k < i + largo / 2; k++) {
                long long x = a[k], y = a[k + largo / 2] * w % MOD;
                a[k] = (x + y) % MOD;
                a[k + largo / 2] = (x - y + MOD) % MOD;
                w = w * raiz % MOD;
            }
        }
    }
    if (alreves) {
        long long inverso = potencia(n, MOD - 2);
        for (long long& x : a) x = x * inverso % MOD;
    }
}

int main() {
    string s;
    cin >> s;
    int n = s.size(), tam = 1;
    while (tam < 2 * n) tam *= 2;
    vector<long long> a(tam), b(tam);
    for (int i = 0; i < n; i++) {
        a[i] = s[i] - '0';
        b[n - 1 - i] = s[i] - '0';
    }
    ntt(a, false);
    ntt(b, false);
    for (int i = 0; i < tam; i++) a[i] = a[i] * b[i] % MOD;
    ntt(a, true);
    for (int k = 1; k < n; k++) cout << a[n - 1 + k] << " ";
    cout << "\n";
}
