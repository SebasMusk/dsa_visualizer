/* ---
titulo: Cuántos unos se escriben contando hasta n
problema: https://cses.fi/problemset/task/1146
original: Counting Bits
tema: bits
nivel: 2
autor: ejemplo
vistas:
entrada: |
  13
salida: |
  25
--- */
// En cada columna de bits los números van por ciclos: p ceros y p unos. Se cuentan los ciclos enteros que
// caben de 0 a n, y lo que asome del último.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n, total = 0;
    cin >> n;
    for (long long p = 1; p <= n; p *= 2) {
        long long enteros = (n + 1) / (2 * p), resto = (n + 1) % (2 * p);
        total += enteros * p + max(0LL, resto - p);
    }
    cout << total << "\n";
}
