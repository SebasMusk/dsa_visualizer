/* ---
titulo: El k-ésimo que no es múltiplo de n
problema: https://codeforces.com/problemset/problem/1352/C
original: K-th Not Divisible by n
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  3 7
  4 12
  2 5
  7 6
salida: |
  10
  15
  9
  6
--- */
// De cada n números seguidos, n - 1 no son múltiplos de n: así se sabe cuántos hay que saltarse hasta el
// k-ésimo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n, k;
        cin >> n >> k;
        long long saltados = (k - 1) / (n - 1);
        cout << k + saltados << "\n";
    }
}
