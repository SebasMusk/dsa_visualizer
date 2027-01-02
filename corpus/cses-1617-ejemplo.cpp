/* ---
titulo: Cuántas cadenas de bits hay
problema: https://cses.fi/problemset/task/1617
original: Bit Strings
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  10
salida: |
  1024
--- */
// Cada bit se elige de dos maneras: 2^n. Como el número se hace enorme, se queda uno con el resto en cada paso.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    int total = 1;
    for (int i = 0; i < n; i++) total = total * 2 % 1000000007;
    cout << total << "\n";
}
