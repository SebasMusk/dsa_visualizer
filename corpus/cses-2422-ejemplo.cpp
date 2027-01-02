/* ---
titulo: El número del medio de la tabla de multiplicar
problema: https://cses.fi/problemset/task/2422
original: Multiplication Table
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
entrada: |
  5
salida: |
  8
--- */
// Búsqueda binaria en la respuesta. En la fila i hay min(n, x / i) números que no pasan de x: se busca el primer x con el que se llega a la mitad de la tabla.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    cin >> n;
    long long lo = 1, hi = n * n;
    while (lo < hi) {
        long long x = (lo + hi) / 2, hay = 0;
        for (int i = 1; i <= n; i++) hay += min(n, x / i);
        if (hay >= (n * n + 1) / 2) hi = x;
        else lo = x + 1;
    }
    cout << lo << "\n";
}
