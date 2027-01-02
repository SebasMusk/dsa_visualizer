/* ---
titulo: Bloques de raíz de n
problema: https://cses.fi/problemset/task/1648
original: Dynamic Range Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  bloque: lista  # 1d cuenta list
entrada: |
  9 3
  3 2 4 5 1 1 5 3 7
  2 2 8
  1 5 6
  2 2 8
salida: |
  21
  26
--- */
// La lista se parte en bloques de unos √n. Una consulta suma bloques enteros y, en los bordes, casilla a
// casilla.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<long long> a(n);
    int B = max(1, (int)sqrt(n));
    vector<long long> bloque(n / B + 1);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
        bloque[i / B] += a[i];
    }
    while (q--) {
        int orden, x, y;
        cin >> orden >> x >> y;
        if (orden == 1) {                       // la posición x pasa a valer y
            bloque[(x - 1) / B] += y - a[x - 1];
            a[x - 1] = y;
            continue;
        }
        long long total = 0;                    // suma de x a y
        int i = x - 1;
        while (i < y) {
            if (i % B == 0 && i + B <= y) {
                total += bloque[i / B];
                i += B;
            } else {
                total += a[i];
                i++;
            }
        }
        cout << total << "\n";
    }
}
