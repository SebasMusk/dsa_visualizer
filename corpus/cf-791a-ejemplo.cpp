/* ---
titulo: Un hermano que crece más deprisa
problema: https://codeforces.com/problemset/problem/791/A
original: Bear and Big Brother
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4 9
salida: |
  3
--- */
// Se hace lo que cuenta el problema, año a año, hasta que el pequeño pesa más.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int a, b, pasan = 0;
    cin >> a >> b;
    while (a <= b) {
        a *= 3;
        b *= 2;
        pasan++;
    }
    cout << pasan << "\n";
}
