/* ---
titulo: En cuántas tiendas me llega el dinero
problema: https://codeforces.com/problemset/problem/706/B
original: Interesting drink
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  precio: lista  # 1d list ordena
entrada: |
  6
  7 3 10 6 11 3
  4
  10
  2
  3
  20
salida: |
  5
  0
  2
  6
--- */
// Con los precios ordenados, los que se pueden pagar están todos al principio: upper_bound dice dónde acaban.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n;
    vector<int> precio(n);
    for (int& x : precio) cin >> x;
    sort(precio.begin(), precio.end());
    cin >> q;
    while (q--) {
        int dinero;
        cin >> dinero;
        cout << upper_bound(precio.begin(), precio.end(), dinero) - precio.begin() << "\n";
    }
}
