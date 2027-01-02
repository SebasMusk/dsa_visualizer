/* ---
titulo: Sumas de números triangulares
problema: https://cses.fi/problemset/task/3406
original: Triangle Number Sums
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  4
  6
  7
  8
  20
salida: |
  1
  2
  3
  2
--- */
// Gauss demostró que con tres siempre basta. Así que solo hay que mirar si basta con uno, o con dos; y
// para saber si un número es triangular se mira si 8·n + 1 es un cuadrado.
#include <bits/stdc++.h>
using namespace std;

bool triangular(long long n) {
    long long raiz = sqrtl(8 * n + 1);
    return raiz * raiz == 8 * n + 1;
}

int cuantos(long long n) {
    if (triangular(n)) return 1;
    for (long long k = 1; k * (k + 1) / 2 < n; k++)
        if (triangular(n - k * (k + 1) / 2)) return 2;
    return 3;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n;
        cin >> n;
        cout << cuantos(n) << "\n";
    }
}
