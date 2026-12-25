/* ---
titulo: Partir en tres trozos que sumen lo mismo
problema: https://codeforces.com/problemset/problem/466/C
original: Number of Ways
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  7
  2 1 -1 0 2 1 1
salida: |
  3
--- */
// Cada trozo tiene que sumar un tercio. En cada sitio en el que se llevan dos tercios se puede hacer el segundo corte, y el primero, en cualquiera de los de antes en los que se
// llevaba uno.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    long long total = accumulate(a.begin(), a.end(), 0LL), llevo = 0, unos = 0, maneras = 0;
    if (total % 3 == 0)
        for (int i = 0; i < n - 1; i++) {               // el último trozo no puede quedarse vacío
            llevo += a[i];
            if (llevo == total / 3 * 2) maneras += unos;
            if (llevo == total / 3) unos++;
        }
    cout << maneras << "\n";
}
