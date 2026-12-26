/* ---
titulo: Collares distintos: Burnside
problema: https://cses.fi/problemset/task/2209
original: Counting Necklaces
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  giros: lista  # 1d cuenta list
entrada: |
  4 3
salida: |
  24
--- */
// Dos collares son el mismo si uno es el otro girado. Burnside: la media, entre los n giros, de cuántos no
// cambian. Un giro de k perlas deja igual al collar si se repite cada mcd(k, n) perlas: m^mcd(k, n).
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
    int n, m;
    cin >> n >> m;
    vector<int> giros(n + 1);               // giros[d]: en cuántos se repite cada d perlas
    for (int k = 0; k < n; k++) giros[gcd(k, n)]++;
    long long total = 0;
    for (int d = 1; d <= n; d++)
        if (giros[d]) total += giros[d] * potencia(m, d) % MOD;
    cout << total % MOD * potencia(n, MOD - 2) % MOD << "\n";      // dividir entre n es multiplicar por su inverso
}
