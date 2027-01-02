/* ---
titulo: La cadena de bits más corta con n subsecuencias
problema: https://cses.fi/problemset/task/2430
original: Binary Subsequences
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  s: texto  # revuelve str texto
entrada: |
  11
salida: |
  0101
--- */
// Sean a y b uno más que las subsecuencias distintas que acaban en 0 y en 1. Añadir un 0 cambia a por a + b; añadir un 1, b por a + b. Es Euclides del revés: hay que llegar a que sumen
// n + 2, y se prueba con todos los repartos, a ver cuál se deshace en menos restas.
#include <bits/stdc++.h>
using namespace std;

int restas(int a, int b) {                      // cuántas hacen falta para llegar a (1, 1)
    int total = 0;
    while (b) {
        total += a / b;
        a %= b;
        swap(a, b);
    }
    return a == 1 ? total - 1 : INT_MAX;
}

int main() {
    int n;
    cin >> n;
    int a = 1;
    for (int i = 1; i < n + 2; i++)
        if (restas(i, n + 2 - i) < restas(a, n + 2 - a)) a = i;
    int b = n + 2 - a;
    string s;
    while (a != b) {
        if (a > b) {
            s += '0';
            a -= b;
        } else {
            s += '1';
            b -= a;
        }
    }
    reverse(s.begin(), s.end());
    cout << s << "\n";
}
