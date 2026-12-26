/* ---
titulo: Sucesiones en las que salen todos
problema: https://cses.fi/problemset/task/2228
original: Counting Sequences
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  5 3
salida: |
  150
--- */
// De todas las sucesiones se quitan aquellas en las que falta alguno; las que tienen dos que faltan se han
// quitado dos veces, se devuelven… Con i que faltan seguro, quedan k - i para cada sitio.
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
    int n, k;
    cin >> n >> k;
    long long total = 0, escoger = 1;           // C(k, i)
    for (int i = 0; i <= k; i++) {
        long long maneras = escoger * potencia(k - i, n) % MOD;
        total = (total + (i % 2 == 0 ? maneras : MOD - maneras)) % MOD;
        escoger = escoger * (k - i) % MOD * potencia(i + 1, MOD - 2) % MOD;
    }
    cout << total << "\n";
}
