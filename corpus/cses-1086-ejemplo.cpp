/* ---
titulo: Escribir 1, 2, 3… hasta gastar las teclas
problema: https://cses.fi/problemset/task/1086
original: Writing Numbers
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  7
salida: |
  14
--- */
// La tecla que antes se gasta es la del 1. Cuántos unos hay del 1 al x se cuenta por columnas, y el último
// x al que se llega se busca partiendo por la mitad.
#include <bits/stdc++.h>
using namespace std;

typedef __int128 grande;                        // con n = 10^18, la cuenta se pasa de un long long

grande unos(long long x) {
    grande total = 0;
    for (grande col = 1; col <= x; col *= 10) {
        long long antes = x / (col * 10), cifra = x / col % 10, detras = x % col;
        total += antes * col;                   // las vueltas enteras de esa columna
        if (cifra > 1) total += col;
        else if (cifra == 1) total += detras + 1;
    }
    return total;
}

int main() {
    long long n, hi = 1;
    cin >> n;
    while (unos(hi) <= n) hi *= 2;
    long long lo = hi / 2;                      // aquí sí se llega, y a hi no
    while (hi - lo > 1) {
        long long x = (lo + hi) / 2;
        if (unos(x) <= n) lo = x;
        else hi = x;
    }
    cout << lo << "\n";
}
